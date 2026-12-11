#!/usr/bin/env python3
"""Manually register one or more Xiaomi fastboot packages into regional manifests."""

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
from scripts.lib.config import load_config  # noqa: E402
from scripts.lib.http import head_probe  # noqa: E402
from scripts.lib.log import configure_logging  # noqa: E402
from scripts.lib.manifest import (  # noqa: E402
    build_entry_from_parsed,
    load_manifest,
    save_manifest,
    upsert_build,
)
from scripts.lib.parser import parse_fastboot_filename  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Add a fastboot build to its regional manifest from a URL or filename."
    )
    parser.add_argument("packages", nargs="+", help="Fastboot .tgz filename(s) or full download URL(s).")
    parser.add_argument("--md5", help="Optional full 32-char MD5 hash (validates single package).")
    parser.add_argument("--sha256", help="Optional full 64-char SHA-256 hash.")
    parser.add_argument("--size", type=int, help="Optional archive size in bytes.")
    parser.add_argument("--no-verify-cdn", action="store_true", help="Skip CDN HEAD reachability check.")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--manifests-dir", type=Path, default=DEFAULT_MANIFESTS_DIR)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="add_firmware")
    config = load_config(args.config)

    if (args.md5 or args.sha256 or args.size) and len(args.packages) > 1:
        logger.error("--md5, --sha256, and --size can only be used with a single package argument")
        return 1

    results: list[dict[str, Any]] = []
    touched_regions: set[str] = set()
    manifests: dict[str, dict[str, Any]] = {}

    for raw_pkg in args.packages:
        try:
            parsed = parse_fastboot_filename(raw_pkg, config)
        except ValueError as exc:
            logger.error("%s", exc)
            return 1

        if args.md5:
            md5_val = args.md5.strip().lower()
            if len(md5_val) != 32 or not md5_val.startswith(parsed.md5_prefix):
                logger.error(
                    "Provided --md5 '%s' does not match filename prefix '%s'",
                    md5_val,
                    parsed.md5_prefix,
                )
                return 1
        else:
            md5_val = None

        size_bytes = args.size
        if not args.no_verify_cdn:
            probed_size = None
            reachable = False
            for url in config.mirror_urls(parsed.version, parsed.filename):
                status, cl = head_probe(url, timeout=15)
                if status == 200:
                    reachable = True
                    probed_size = cl
                    break
            if not reachable:
                logger.error("Package %s is not reachable on any configured CDN mirror", parsed.filename)
                return 1
            if size_bytes is None:
                size_bytes = probed_size

        manifest = manifests.setdefault(
            parsed.region,
            load_manifest(parsed.region, args.manifests_dir),
        )
        entry = build_entry_from_parsed(
            parsed,
            md5=md5_val,
            sha256=args.sha256.strip().lower() if args.sha256 else None,
            size_bytes=size_bytes,
        )
        inserted = upsert_build(manifest, entry)
        if inserted:
            touched_regions.add(parsed.region)
            logger.info("Added %s to %s manifest", parsed.version, parsed.region)
        else:
            if any(entry.get(k) is not None for k in ("md5", "sha256", "size_bytes")):
                touched_regions.add(parsed.region)
            logger.info("Version %s already present in %s manifest", parsed.version, parsed.region)

        results.append({"region": parsed.region, "inserted": inserted, **entry})

    if not args.dry_run:
        for region in sorted(touched_regions):
            save_manifest(manifests[region], args.manifests_dir)

    if args.json_output:
        print(json.dumps({"results": results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
