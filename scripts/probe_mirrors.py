#!/usr/bin/env python3
"""Probe Xiaomi CDN mirrors for availability, size, and download throughput."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.lib import DEFAULT_CONFIG_PATH, DEFAULT_MANIFESTS_DIR  # noqa: E402
from scripts.lib.config import DeviceConfig, load_config  # noqa: E402
from scripts.lib.http import head_probe, sample_mirror_speed  # noqa: E402
from scripts.lib.log import configure_logging  # noqa: E402
from scripts.lib.manifest import find_build  # noqa: E402
from scripts.lib.parser import parse_fastboot_filename  # noqa: E402


def resolve_target_package(
    target: str,
    config: DeviceConfig,
    manifests_dir: Path,
) -> tuple[str, str]:
    """Resolve a version string or fastboot filename/URL into `(version, filename)`."""
    if target.endswith(".tgz") or "://" in target:
        parsed = parse_fastboot_filename(target, config)
        return parsed.version, parsed.filename
    _, _, build = find_build(config, target, manifests_dir)
    return build["version"], build["filename"]


def probe_package_mirrors(
    version: str,
    filename: str,
    config: DeviceConfig,
    *,
    speed_test: bool = True,
) -> list[dict[str, Any]]:
    """Probe all configured mirrors and return reachable entries sorted fastest-first."""
    urls = config.mirror_urls(version, filename)
    reachable: list[dict[str, Any]] = []

    for url in urls:
        status, size = head_probe(url, timeout=15)
        host = url.split("/")[2]
        if status == 200:
            reachable.append(
                {
                    "host": host,
                    "url": url,
                    "status": status,
                    "size_bytes": size,
                    "speed_mib_s": None,
                }
            )

    if speed_test and len(reachable) > 1:
        for item in reachable:
            item["speed_mib_s"] = round(sample_mirror_speed(item["url"]), 2)
        reachable.sort(key=lambda item: item["speed_mib_s"] or 0.0, reverse=True)

    return reachable


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Probe CDN mirrors for a fastboot build.")
    parser.add_argument("target", help="Firmware version (e.g., OS3.0.305.0.WNEIDXM) or .tgz filename/URL.")
    parser.add_argument(
        "--no-speed-test",
        action="store_true",
        help="Skip 4 MiB byte-range throughput sampling and only run HTTP HEAD checks.",
    )
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--manifests-dir", type=Path, default=DEFAULT_MANIFESTS_DIR)
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="probe_mirrors")
    config = load_config(args.config)

    try:
        version, filename = resolve_target_package(args.target, config, args.manifests_dir)
    except (KeyError, ValueError) as exc:
        logger.error("%s", exc)
        return 1

    mirrors = probe_package_mirrors(
        version,
        filename,
        config,
        speed_test=not args.no_speed_test,
    )
    if not mirrors:
        logger.error("No reachable CDN mirrors found for %s (%s)", version, filename)
        return 1

    if args.json_output:
        print(json.dumps({"version": version, "filename": filename, "mirrors": mirrors}, indent=2))
    else:
        for m in mirrors:
            speed_str = f", {m['speed_mib_s']:.2f} MiB/s" if m["speed_mib_s"] is not None else ""
            logger.info("%s -> HTTP %d (%s bytes%s)", m["host"], m["status"], m["size_bytes"], speed_str)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
