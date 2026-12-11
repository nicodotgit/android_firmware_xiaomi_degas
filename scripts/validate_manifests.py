#!/usr/bin/env python3
"""Validate device config and regional firmware manifests."""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.lib import DEFAULT_CONFIG_PATH, DEFAULT_MANIFESTS_DIR  # noqa: E402
from scripts.lib.config import load_config  # noqa: E402
from scripts.lib.http import head_probe  # noqa: E402
from scripts.lib.log import configure_logging  # noqa: E402
from scripts.lib.manifest import load_manifest, validate_manifest_data  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate manifests and device configuration.")
    parser.add_argument("--region", action="append", dest="regions", help="Region(s) to validate.")
    parser.add_argument(
        "--check-cdn",
        action="store_true",
        help="Verify every build is reachable on at least one configured CDN mirror via HTTP HEAD.",
    )
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--manifests-dir", type=Path, default=DEFAULT_MANIFESTS_DIR)
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="validate_manifests")
    config = load_config(args.config)

    if not args.regions or "all" in args.regions:
        selected_regions = list(config.regions.keys())
    else:
        unknown = [r for r in args.regions if r not in config.regions]
        if unknown:
            logger.error("Unknown region(s): %s", ", ".join(unknown))
            return 1
        selected_regions = args.regions

    errors: list[str] = []
    global_versions: dict[str, str] = {}
    counts: dict[str, int] = {}
    cdn_jobs: list[tuple[str, str, str]] = []

    for region in selected_regions:
        manifest = load_manifest(region, args.manifests_dir)
        region_errors = validate_manifest_data(manifest, region, config)
        errors.extend(region_errors)
        builds = manifest.get("builds", [])
        counts[region] = len(builds)
        for build in builds:
            version = build.get("version", "")
            if version in global_versions:
                errors.append(
                    f"Version '{version}' duplicated across '{global_versions[version]}' and '{region}'"
                )
            else:
                global_versions[version] = region
            if args.check_cdn and build.get("status") != "unavailable":
                cdn_jobs.append((region, version, build["filename"]))

    if args.check_cdn and cdn_jobs:
        logger.info("Checking CDN availability for %d build(s)...", len(cdn_jobs))

        def _probe(job: tuple[str, str, str]) -> tuple[str, str, bool]:
            region, version, filename = job
            for url in config.mirror_urls(version, filename):
                status, _ = head_probe(url, timeout=15)
                if status == 200:
                    return region, version, True
            return region, version, False

        with cf.ThreadPoolExecutor(max_workers=20) as pool:
            for region, version, ok in pool.map(_probe, cdn_jobs):
                if not ok:
                    errors.append(f"{region}/{version}: unreachable on all configured CDN mirrors")

    for err in errors:
        logger.error("%s", err)

    total_builds = sum(counts.values())
    if not errors:
        logger.info(
            "Validation passed: %d build(s) across %d region(s)",
            total_builds,
            len(selected_regions),
        )

    if args.json_output:
        print(
            json.dumps(
                {
                    "valid": len(errors) == 0,
                    "total_builds": total_builds,
                    "region_counts": counts,
                    "errors": errors,
                },
                indent=2,
            )
        )

    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
