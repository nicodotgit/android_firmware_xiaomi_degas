#!/usr/bin/env python3
"""Compute the prioritized firmware dump queue and GitHub Actions matrix."""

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
from scripts.lib.github_api import GitHubAPIError, GitHubClient  # noqa: E402
from scripts.lib.log import configure_logging, write_github_output  # noqa: E402
from scripts.lib.manifest import load_all_manifests, sort_builds  # noqa: E402
from scripts.lib.parser import version_sort_key  # noqa: E402


def plan_dump_queue(
    config: DeviceConfig,
    manifests: dict[str, dict[str, Any]],
    *,
    published_tags: set[str] | None = None,
    regions: list[str] | None = None,
    version_filter: str | None = None,
    max_jobs: int = 6,
    backfill_order: str = "newest",
) -> list[dict[str, str]]:
    """Build a prioritized dump queue with Tier-1 latest-per-region preemption."""
    published = published_tags or set()
    target_regions = regions or list(config.regions.keys())

    tier1: list[tuple[str, dict[str, Any]]] = []
    tier2: list[tuple[str, dict[str, Any]]] = []

    for region in target_regions:
        builds = sort_builds(list(manifests.get(region, {}).get("builds", [])))
        if not builds:
            continue

        for idx, build in enumerate(builds):
            ver = build["version"]
            if version_filter and ver != version_filter:
                continue
            if build.get("status") == "unavailable":
                continue

            tag = build.get("release_tag") or ver
            is_released = build.get("status") == "released" and (
                not published_tags or tag in published
            )
            if published_tags and tag in published:
                is_released = True

            if is_released and not version_filter:
                continue

            if idx == 0 and not version_filter:
                tier1.append((region, build))
            else:
                tier2.append((region, build))

    tier1.sort(
        key=lambda item: version_sort_key(item[1]["version"], item[1]["build_date"]),
        reverse=True,
    )
    tier2.sort(
        key=lambda item: version_sort_key(item[1]["version"], item[1]["build_date"]),
        reverse=(backfill_order == "newest"),
    )

    ordered: list[dict[str, str]] = []
    seen_versions: set[str] = set()
    for tier_name, items in (("latest", tier1), ("backfill", tier2)):
        for region, build in items:
            ver = build["version"]
            if ver in seen_versions:
                continue
            seen_versions.add(ver)
            ordered.append(
                {
                    "region": region,
                    "version": ver,
                    "build_date": build["build_date"],
                    "tier": tier_name,
                }
            )

    if max_jobs > 0:
        return ordered[:max_jobs]
    return ordered


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Plan prioritized firmware dump jobs with latest-per-region preemption."
    )
    parser.add_argument("--max", type=int, default=6, dest="max_jobs", help="Max jobs (0 = unlimited).")
    parser.add_argument("--region", action="append", dest="regions", help="Filter by region key.")
    parser.add_argument("--version", help="Plan a specific build version.")
    parser.add_argument(
        "--order",
        choices=("newest", "oldest"),
        default="newest",
        help="Order for Tier-2 historical backfill (default: newest).",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Do not query GitHub Releases API; rely solely on manifest statuses.",
    )
    parser.add_argument("--repo", help="GitHub repository override (owner/repo).")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--manifests-dir", type=Path, default=DEFAULT_MANIFESTS_DIR)
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="plan_dumps")
    config = load_config(args.config)

    if args.regions and "all" not in args.regions:
        unknown = [r for r in args.regions if r not in config.regions]
        if unknown:
            logger.error("Unknown region(s): %s", ", ".join(unknown))
            return 1
        selected_regions = args.regions
    else:
        selected_regions = list(config.regions.keys())

    published_tags: set[str] = set()
    if not args.offline:
        repo = config.repository(args.repo)
        client = GitHubClient(repo)
        try:
            releases = client.list_releases()
            published_tags = {
                r["tag_name"]
                for r in releases
                if not r.get("draft", False) and r.get("tag_name")
            }
            draft_tags = [r["tag_name"] for r in releases if r.get("draft", False)]
            if draft_tags:
                logger.warning(
                    "Found %d incomplete draft release(s): %s",
                    len(draft_tags),
                    ", ".join(draft_tags),
                )
            logger.info("Fetched %d published release(s) from %s", len(published_tags), repo)
        except GitHubAPIError as exc:
            logger.warning("Could not query GitHub releases (%s); falling back to manifest state", exc)

    manifests = load_all_manifests(config, args.manifests_dir)
    planned = plan_dump_queue(
        config,
        manifests,
        published_tags=published_tags,
        regions=selected_regions,
        version_filter=args.version,
        max_jobs=args.max_jobs,
        backfill_order=args.order,
    )

    matrix = {"include": [{"region": item["region"], "version": item["version"]} for item in planned]}
    write_github_output(
        {
            "matrix": json.dumps(matrix, separators=(",", ":")),
            "has_jobs": "true" if planned else "false",
            "count": str(len(planned)),
        }
    )

    if args.json_output:
        print(json.dumps({"count": len(planned), "matrix": matrix, "jobs": planned}, indent=2))
    else:
        if not planned:
            logger.info("No pending firmware dumps planned")
        else:
            logger.info("Planned %d firmware dump job(s):", len(planned))
            for idx, item in enumerate(planned, 1):
                logger.info(
                    "  %2d. [%s] %s (%s, %s)",
                    idx,
                    item["tier"],
                    item["version"],
                    item["region"],
                    item["build_date"],
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
