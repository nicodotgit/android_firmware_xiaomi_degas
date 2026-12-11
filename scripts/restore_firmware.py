#!/usr/bin/env python3
"""Download a firmware release and reconstruct a flashable fastboot directory using layout.json."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.lib import DEFAULT_CONFIG_PATH  # noqa: E402
from scripts.lib.config import load_config  # noqa: E402
from scripts.lib.github_api import GitHubClient  # noqa: E402
from scripts.lib.http import download_file_urllib  # noqa: E402
from scripts.lib.log import configure_logging  # noqa: E402

IO_CHUNK_SIZE = 8 * 1024 * 1024


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(IO_CHUNK_SIZE)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _parse_only_filters(raw_only: list[str] | None) -> set[str]:
    if not raw_only:
        return set()
    selected: set[str] = set()
    for item in raw_only:
        for token in item.split(","):
            cleaned = token.strip()
            if cleaned:
                selected.add(cleaned)
    return selected


def _matches_only(entry: dict[str, Any], filters: set[str]) -> bool:
    if not filters:
        return True
    rel_path = entry["path"]
    basename = Path(rel_path).name
    return rel_path in filters or basename in filters


def restore_from_layout(
    layout: dict[str, Any],
    output_dir: Path,
    *,
    assets_dir: Path | None = None,
    asset_fetcher: Any = None,
    only: set[str] | None = None,
    flat: bool = False,
    verify: bool = True,
    logger: Any = None,
) -> dict[str, Any]:
    """Reconstruct files specified in `layout` into `output_dir` from `assets_dir` or `asset_fetcher`."""
    files = layout.get("files", [])
    if only:
        matched = [f for f in files if _matches_only(f, only)]
        matched_names = {f["path"] for f in matched} | {Path(f["path"]).name for f in matched}
        missing = sorted(token for token in only if token not in matched_names)
        if missing:
            raise ValueError(f"Requested file(s) not found in layout.json: {', '.join(missing)}")
    else:
        matched = files

    root_dir = layout.get("root_dir", "")
    dest_base = output_dir if (flat or not root_dir) else (output_dir / root_dir)
    dest_base.mkdir(parents=True, exist_ok=True)

    restored_paths: list[str] = []
    with tempfile.TemporaryDirectory(prefix="degas_restore_") as tmp:
        staging_dir = Path(tmp)

        def _obtain_asset(asset_name: str, expected_sha256: str | None) -> Path:
            if assets_dir is not None:
                local_path = assets_dir / asset_name
                if not local_path.is_file():
                    raise FileNotFoundError(f"Missing release asset in {assets_dir}: {asset_name}")
            else:
                local_path = staging_dir / asset_name
                if not local_path.exists():
                    if logger:
                        logger.info("Downloading release asset: %s", asset_name)
                    asset_fetcher(asset_name, local_path)
            if verify and expected_sha256:
                actual_sha = _sha256_file(local_path)
                if actual_sha != expected_sha256:
                    raise ValueError(
                        f"SHA-256 mismatch for asset {asset_name}: "
                        f"got {actual_sha}, expected {expected_sha256}"
                    )
            return local_path

        for entry in matched:
            rel_path = Path(entry["path"])
            if flat:
                target_path = dest_base / rel_path.name
            else:
                if rel_path.is_absolute() or ".." in rel_path.parts:
                    raise ValueError(f"Unsafe path in layout.json: {entry['path']}")
                target_path = dest_base / rel_path
            target_path.parent.mkdir(parents=True, exist_ok=True)

            if entry.get("empty") or entry.get("asset") is None and not entry.get("split"):
                target_path.write_bytes(b"")
            elif entry.get("split"):
                hasher = hashlib.sha256()
                with target_path.open("wb") as out_fh:
                    for part in entry["parts"]:
                        part_path = _obtain_asset(part["asset"], part.get("sha256"))
                        with part_path.open("rb") as part_fh:
                            while True:
                                chunk = part_fh.read(IO_CHUNK_SIZE)
                                if not chunk:
                                    break
                                out_fh.write(chunk)
                                hasher.update(chunk)
                        if assets_dir is None:
                            part_path.unlink(missing_ok=True)
                if verify and hasher.hexdigest() != entry["sha256"]:
                    target_path.unlink(missing_ok=True)
                    raise ValueError(
                        f"Reassembled SHA-256 mismatch for {entry['path']}: "
                        f"got {hasher.hexdigest()}, expected {entry['sha256']}"
                    )
            else:
                asset_path = _obtain_asset(entry["asset"], entry.get("sha256"))
                if assets_dir is not None:
                    shutil.copy2(asset_path, target_path)
                else:
                    shutil.move(str(asset_path), str(target_path))

            if entry.get("executable"):
                os.chmod(target_path, 0o755)
            restored_paths.append(str(target_path))

    return {
        "output_dir": str(dest_base),
        "restored_count": len(restored_paths),
        "files": restored_paths,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Restore a flashable fastboot package (or selected files) from a GitHub Release."
    )
    parser.add_argument("version", nargs="?", help="Release tag/version (e.g., OS3.0.305.0.WNEIDXM).")
    parser.add_argument("-o", "--output-dir", type=Path, required=True, help="Output directory.")
    parser.add_argument(
        "--from-dir",
        type=Path,
        help="Reconstruct offline from a local directory containing release assets + layout.json.",
    )
    parser.add_argument(
        "--only",
        action="append",
        help="Comma-separated or repeatable file paths/basenames (e.g., boot.img,init_boot.img).",
    )
    parser.add_argument(
        "--flat",
        action="store_true",
        help="Place restored files directly in --output-dir without nested subdirectories.",
    )
    parser.add_argument("--no-verify", action="store_true", help="Skip SHA-256 verification.")
    parser.add_argument("--repo", help="GitHub repository override (owner/repo).")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="restore_firmware")
    config = load_config(args.config)
    only_filters = _parse_only_filters(args.only)

    if not args.from_dir and not args.version:
        logger.error("Provide a release version/tag or --from-dir")
        return 1

    try:
        if args.from_dir:
            layout_path = args.from_dir / "layout.json"
            if not layout_path.is_file():
                raise FileNotFoundError(f"Missing layout.json in {args.from_dir}")
            layout = json.loads(layout_path.read_text(encoding="utf-8"))
            result = restore_from_layout(
                layout,
                args.output_dir,
                assets_dir=args.from_dir,
                only=only_filters,
                flat=args.flat,
                verify=not args.no_verify,
                logger=logger,
            )
        else:
            repo = config.repository(args.repo)
            gh = GitHubClient(repo)
            release = gh.get_release_by_tag(args.version, include_drafts=False)
            if not release:
                raise RuntimeError(f"Release '{args.version}' not found in {repo}")
            assets_by_name = {a["name"]: a for a in release.get("assets", [])}
            if "layout.json" not in assets_by_name:
                raise RuntimeError(f"Release '{args.version}' does not contain layout.json")

            with tempfile.TemporaryDirectory(prefix="degas_layout_") as tmp:
                layout_file = Path(tmp) / "layout.json"
                download_file_urllib(
                    assets_by_name["layout.json"]["browser_download_url"],
                    layout_file,
                    expected_size=assets_by_name["layout.json"].get("size"),
                )
                layout = json.loads(layout_file.read_text(encoding="utf-8"))

            def _fetch_asset(asset_name: str, dest: Path) -> None:
                if asset_name not in assets_by_name:
                    raise FileNotFoundError(f"Asset '{asset_name}' missing from release {args.version}")
                gh.download_asset(assets_by_name[asset_name], dest)

            result = restore_from_layout(
                layout,
                args.output_dir,
                asset_fetcher=_fetch_asset,
                only=only_filters,
                flat=args.flat,
                verify=not args.no_verify,
                logger=logger,
            )
    except Exception as exc:
        logger.error("Restore failed: %s", exc)
        return 1

    logger.info("Restored %d file(s) into %s", result["restored_count"], result["output_dir"])
    if args.json_output:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
