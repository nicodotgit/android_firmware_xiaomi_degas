#!/usr/bin/env python3
"""Discover new Xiaomi fastboot ROMs from Mi Community and tracker feeds."""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.lib import DEFAULT_CONFIG_PATH, DEFAULT_MANIFESTS_DIR  # noqa: E402
from scripts.lib.config import DeviceConfig, load_config  # noqa: E402
from scripts.lib.http import fetch_json, fetch_text, head_probe  # noqa: E402
from scripts.lib.log import configure_logging, write_github_output  # noqa: E402
from scripts.lib.manifest import (  # noqa: E402
    build_entry_from_parsed,
    load_all_manifests,
    save_manifest,
    upsert_build,
)
from scripts.lib.parser import extract_filename, parse_fastboot_filename  # noqa: E402

MI_COMMUNITY_HEADERS = {
    "Accept": "application/json",
    "Origin": "https://new.c.mi.com",
    "Referer": "https://new.c.mi.com/",
}


def fetch_mi_community_candidates(config: DeviceConfig) -> list[str]:
    """Fetch candidate fastboot filenames from Mi Community `getlinepackagelist`."""
    url = config.sources["mi_community_url"]
    payload = fetch_json(url, headers=MI_COMMUNITY_HEADERS, timeout=20)
    if not isinstance(payload, dict) or payload.get("code") != 0:
        raise RuntimeError(f"Unexpected Mi Community response: {payload}")

    candidates: list[str] = []
    prefix = f"{config.codename}_"
    for item in payload.get("data") or []:
        key = str(item.get("key", ""))
        if not key.startswith(prefix):
            continue
        if not config.region_by_mi_key(key):
            continue
        pkg_url = str(item.get("package_url", "")).strip()
        if pkg_url:
            candidates.append(extract_filename(pkg_url))
    return candidates


def parse_tracker_latest_yml(text: str, codename: str) -> list[str]:
    """Extract fastboot `.tgz` filenames for `codename` from tracker `latest.yml` text."""
    pattern = re.compile(rf"\b({re.escape(codename)}_[a-z0-9_]+_images_[^\s\"'<>]+\.tgz)\b")
    return sorted(set(pattern.findall(text)))


def parse_tracker_rss_xml(xml_text: str, codename: str) -> list[str]:
    """Extract fastboot `.tgz` filenames for `codename` from tracker RSS XML."""
    root = ET.fromstring(xml_text)
    pattern = re.compile(rf"({re.escape(codename)}_[a-z0-9_]+_images_[^\s\"'<>]+\.tgz)")
    found: set[str] = set()
    for elem in root.iter():
        if elem.text:
            found.update(pattern.findall(elem.text))
        for attr_val in elem.attrib.values():
            found.update(pattern.findall(attr_val))
    return sorted(found)


def fetch_tracker_candidates(config: DeviceConfig) -> list[str]:
    """Fetch candidate fastboot filenames from XiaomiFirmwareUpdater tracker feeds."""
    found: set[str] = set()
    errors: list[str] = []

    latest_url = config.sources.get("tracker_latest_url")
    if latest_url:
        try:
            found.update(parse_tracker_latest_yml(fetch_text(latest_url, timeout=30), config.codename))
        except Exception as exc:
            errors.append(f"tracker_latest_url: {exc}")

    rss_url = config.sources.get("tracker_rss_url")
    if rss_url:
        try:
            found.update(parse_tracker_rss_xml(fetch_text(rss_url, timeout=20), config.codename))
        except Exception as exc:
            errors.append(f"tracker_rss_url: {exc}")

    if not found and len(errors) == sum(1 for u in (latest_url, rss_url) if u):
        raise RuntimeError("; ".join(errors))
    return sorted(found)


def _probe_cdn_size(config: DeviceConfig, version: str, filename: str) -> int | None:
    """Return byte size from the first mirror responding 200 OK, or None."""
    for url in config.mirror_urls(version, filename):
        status, size = head_probe(url, timeout=15)
        if status == 200:
            return size
    return None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Discover new fastboot packages from upstream Xiaomi sources."
    )
    parser.add_argument(
        "--region",
        action="append",
        dest="regions",
        help="Filter by region key (repeatable, or 'all'). Defaults to all configured regions.",
    )
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--manifests-dir", type=Path, default=DEFAULT_MANIFESTS_DIR)
    parser.add_argument(
        "--no-verify-cdn",
        action="store_true",
        help="Skip HTTP HEAD verification against Xiaomi CDN mirrors.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Do not write updated manifests.")
    parser.add_argument("--json", action="store_true", dest="json_output", help="Print JSON summary.")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="check_updates")
    config = load_config(args.config)

    if not args.regions or "all" in args.regions:
        selected_regions = set(config.regions.keys())
    else:
        unknown = [r for r in args.regions if r not in config.regions]
        if unknown:
            logger.error("Unknown region(s): %s", ", ".join(unknown))
            return 1
        selected_regions = set(args.regions)

    candidates: set[str] = set()
    source_errors: list[str] = []

    try:
        mi_items = fetch_mi_community_candidates(config)
        logger.info("Mi Community API returned %d candidate(s)", len(mi_items))
        candidates.update(mi_items)
    except Exception as exc:
        logger.warning("Mi Community API check failed: %s", exc)
        source_errors.append(f"mi_community: {exc}")

    try:
        tracker_items = fetch_tracker_candidates(config)
        logger.info("Tracker feeds returned %d candidate(s)", len(tracker_items))
        candidates.update(tracker_items)
    except Exception as exc:
        logger.warning("Tracker feeds check failed: %s", exc)
        source_errors.append(f"tracker: {exc}")

    if len(source_errors) == 2:
        logger.error("All upstream discovery sources failed: %s", "; ".join(source_errors))
        return 1

    manifests = load_all_manifests(config, args.manifests_dir)
    existing_by_region = {
        region: {b["version"] for b in manifest.get("builds", [])}
        for region, manifest in manifests.items()
    }

    pending_verify = []
    for filename in sorted(candidates):
        try:
            parsed = parse_fastboot_filename(filename, config)
        except ValueError as exc:
            logger.debug("Ignoring candidate %s: %s", filename, exc)
            continue

        if parsed.region not in selected_regions:
            continue
        if parsed.version in existing_by_region[parsed.region]:
            continue
        pending_verify.append(parsed)

    added: list[dict[str, Any]] = []
    updated_regions: set[str] = set()

    if pending_verify:
        sizes: dict[str, int | None] = {}
        if args.no_verify_cdn:
            sizes = {p.version: None for p in pending_verify}
        else:
            def _check(pkg):
                return pkg.version, _probe_cdn_size(config, pkg.version, pkg.filename)

            with cf.ThreadPoolExecutor(max_workers=min(8, len(pending_verify))) as pool:
                for ver, size in pool.map(_check, pending_verify):
                    sizes[ver] = size

        for parsed in pending_verify:
            size_bytes = sizes.get(parsed.version)
            if not args.no_verify_cdn and size_bytes is None:
                logger.warning(
                    "Skipping %s (%s): not reachable on configured CDN mirrors",
                    parsed.version,
                    parsed.region,
                )
                continue

            entry = build_entry_from_parsed(parsed, size_bytes=size_bytes)
            if upsert_build(manifests[parsed.region], entry):
                updated_regions.add(parsed.region)
                added.append({"region": parsed.region, **entry})
                logger.info(
                    "Added %s (%s, %s, HyperOS %s)",
                    parsed.version,
                    parsed.region,
                    parsed.build_date,
                    parsed.hyperos,
                )

    if updated_regions and not args.dry_run:
        for region in sorted(updated_regions):
            save_manifest(manifests[region], args.manifests_dir)
    elif not added:
        logger.info("No new firmware builds discovered")

    write_github_output(
        {
            "updates_added": str(len(added)),
            "updated_regions": ",".join(sorted(updated_regions)),
        }
    )

    if args.json_output:
        print(
            json.dumps(
                {
                    "added_count": len(added),
                    "updated_regions": sorted(updated_regions),
                    "added": added,
                },
                indent=2,
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
