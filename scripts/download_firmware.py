#!/usr/bin/env python3
"""Download a Xiaomi fastboot `.tgz` archive and verify its MD5 integrity."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.lib import DEFAULT_CONFIG_PATH, DEFAULT_MANIFESTS_DIR  # noqa: E402
from scripts.lib.config import load_config  # noqa: E402
from scripts.lib.http import download_file_urllib  # noqa: E402
from scripts.lib.log import configure_logging, write_github_output  # noqa: E402
from scripts.lib.manifest import find_build  # noqa: E402
from scripts.lib.parser import parse_fastboot_filename  # noqa: E402
from scripts.probe_mirrors import probe_package_mirrors  # noqa: E402


def compute_hashes(file_path: Path, chunk_size: int = 8 * 1024 * 1024) -> tuple[str, str, int]:
    """Stream a file once and return `(md5_hex, sha256_hex, total_bytes)`."""
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    total = 0
    with file_path.open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            md5.update(chunk)
            sha256.update(chunk)
            total += len(chunk)
    return md5.hexdigest(), sha256.hexdigest(), total


def _download_with_aria2(urls: list[str], dest: Path) -> None:
    cmd = [
        "aria2c",
        "-x",
        "16",
        "-s",
        "16",
        "-k",
        "1M",
        "--max-tries=10",
        "--retry-wait=5",
        "--connect-timeout=15",
        "--timeout=60",
        "--max-file-not-found=3",
        "--file-allocation=none",
        "--continue=true",
        "--summary-interval=30",
        "-d",
        str(dest.parent),
        "-o",
        dest.name,
        *urls,
    ]
    res = subprocess.run(cmd, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"aria2c exited with status {res.returncode}")


def verify_archive_integrity(
    file_path: Path,
    *,
    expected_prefix: str,
    expected_md5: str | None = None,
    expected_size: int | None = None,
) -> tuple[str, str, int]:
    """Verify downloaded archive size, MD5 prefix, and full MD5; unlink if corrupt."""
    md5_hex, sha256_hex, actual_size = compute_hashes(file_path)

    errors: list[str] = []
    if expected_size is not None and actual_size != expected_size:
        errors.append(f"size mismatch: got {actual_size} bytes, expected {expected_size}")
    if not md5_hex.startswith(expected_prefix):
        errors.append(
            f"MD5 prefix mismatch: got '{md5_hex[:len(expected_prefix)]}', expected '{expected_prefix}'"
        )
    if expected_md5 and md5_hex != expected_md5:
        errors.append(f"full MD5 mismatch: got '{md5_hex}', expected '{expected_md5}'")

    if errors:
        file_path.unlink(missing_ok=True)
        raise ValueError("; ".join(errors))

    return md5_hex, sha256_hex, actual_size


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Download a fastboot .tgz archive and verify its MD5 checksum."
    )
    parser.add_argument("target", help="Firmware version (e.g., OS3.0.305.0.WNEIDXM) or .tgz filename/URL.")
    parser.add_argument("-o", "--output-dir", type=Path, default=Path("."), help="Destination directory.")
    parser.add_argument("--url", help="Explicit download URL override (skips mirror probing).")
    parser.add_argument("--no-aria2", action="store_true", help="Force Python stdlib downloader.")
    parser.add_argument("--meta-out", type=Path, help="Optional path to write JSON download metadata.")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--manifests-dir", type=Path, default=DEFAULT_MANIFESTS_DIR)
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="download_firmware")
    config = load_config(args.config)

    expected_md5: str | None = None
    expected_size: int | None = None
    if args.target.endswith(".tgz") or "://" in args.target:
        try:
            parsed = parse_fastboot_filename(args.target, config)
        except ValueError as exc:
            logger.error("%s", exc)
            return 1
        version = parsed.version
        filename = parsed.filename
        md5_prefix = parsed.md5_prefix
        if "://" in args.target and not args.url:
            candidate_mirrors = [{"url": args.target, "size_bytes": None}]
        else:
            candidate_mirrors = None
    else:
        try:
            _, _, build = find_build(config, args.target, args.manifests_dir)
        except KeyError as exc:
            logger.error("%s", exc)
            return 1
        version = build["version"]
        filename = build["filename"]
        md5_prefix = build["md5_prefix"]
        expected_md5 = build.get("md5")
        expected_size = build.get("size_bytes")
        candidate_mirrors = None

    if args.url:
        mirrors = [{"url": args.url, "size_bytes": expected_size}]
    elif candidate_mirrors is not None:
        mirrors = candidate_mirrors
    else:
        mirrors = probe_package_mirrors(version, filename, config, speed_test=True)
        if not mirrors:
            logger.error("No reachable CDN mirrors found for %s", version)
            return 1

    args.output_dir.mkdir(parents=True, exist_ok=True)
    dest = args.output_dir / filename
    use_aria2 = bool(shutil.which("aria2c")) and not args.no_aria2

    source_url: str | None = None
    last_err: Exception | None = None

    if use_aria2 and len(mirrors) > 1:
        mirror_urls = [m["url"] for m in mirrors]
        logger.info("Downloading %s via aria2c (%d mirrors)", filename, len(mirror_urls))
        try:
            _download_with_aria2(mirror_urls, dest)
            source_url = mirror_urls[0]
        except Exception as exc:
            last_err = exc
            logger.warning("Multi-mirror aria2c download failed: %s", exc)

    if source_url is None:
        for idx, mirror in enumerate(mirrors):
            url = mirror["url"]
            size_hint = mirror.get("size_bytes") or expected_size
            if idx > 0 or (use_aria2 and len(mirrors) > 1):
                time.sleep(5)
            logger.info("Downloading %s from %s", filename, url)
            try:
                if use_aria2:
                    _download_with_aria2([url], dest)
                else:
                    download_file_urllib(url, dest, expected_size=size_hint)
                source_url = url
                break
            except Exception as exc:
                last_err = exc
                logger.warning("Download attempt failed from %s: %s", url, exc)

    if source_url is None or not dest.exists():
        logger.error("All download attempts failed: %s", last_err)
        return 1

    try:
        md5_hex, sha256_hex, actual_size = verify_archive_integrity(
            dest,
            expected_prefix=md5_prefix,
            expected_md5=expected_md5,
            expected_size=expected_size,
        )
    except ValueError as exc:
        logger.error("Integrity verification failed for %s: %s", filename, exc)
        return 1

    logger.info("Verified %s (%d bytes, md5=%s)", filename, actual_size, md5_hex)
    write_github_output(
        {
            "version": version,
            "filename": filename,
            "archive_path": str(dest),
            "size_bytes": str(actual_size),
            "md5": md5_hex,
            "sha256": sha256_hex,
            "source_url": source_url,
        }
    )

    payload = {
        "version": version,
        "filename": filename,
        "path": str(dest),
        "size_bytes": actual_size,
        "md5": md5_hex,
        "sha256": sha256_hex,
        "source_url": source_url,
    }
    if args.meta_out:
        args.meta_out.parent.mkdir(parents=True, exist_ok=True)
        args.meta_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    if args.json_output:
        print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
