#!/usr/bin/env python3
"""Apply dump results, merge prepared manifests, and reconcile against live GitHub Releases."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.lib import DEFAULT_CONFIG_PATH, DEFAULT_MANIFESTS_DIR  # noqa: E402
from scripts.lib.config import load_config  # noqa: E402
from scripts.lib.github_api import GitHubAPIError, GitHubClient  # noqa: E402
from scripts.lib.log import configure_logging  # noqa: E402
from scripts.lib.manifest import (  # noqa: E402
    find_build,
    load_all_manifests,
    load_manifest,
    save_manifest,
    upsert_build,
)

BODY_MD5_RE = re.compile(r"\|\s*Archive MD5\s*\|\s*`([0-9a-f]{32})`\s*\|")
BODY_SHA256_RE = re.compile(r"\|\s*Archive SHA-256\s*\|\s*`([0-9a-f]{64})`\s*\|")


def _normalize_iso_utc(raw: str | None) -> str | None:
    if not raw:
        return None
    return raw[:19] + "Z" if len(raw) >= 19 else raw


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Merge dump result JSON files and optional live release state into manifests/."
    )
    parser.add_argument("result_files", nargs="*", type=Path, help="Path(s) to result JSON files.")
    parser.add_argument(
        "--merge-manifests",
        type=Path,
        help="Optional directory of prepared manifests to merge into --manifests-dir.",
    )
    parser.add_argument(
        "--sync-github",
        action="store_true",
        help="Reconcile manifests against live published GitHub Releases.",
    )
    parser.add_argument("--repo", help="GitHub repository override (owner/repo).")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--manifests-dir", type=Path, default=DEFAULT_MANIFESTS_DIR)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="apply_results")
    config = load_config(args.config)

    manifests_cache: dict[str, dict[str, Any]] = load_all_manifests(config, args.manifests_dir)
    touched_regions: set[str] = set()
    applied: list[dict[str, Any]] = []

    if args.merge_manifests:
        if not args.merge_manifests.is_dir():
            logger.error("Prepared manifests directory not found: %s", args.merge_manifests)
            return 1
        for region in config.regions:
            src_path = args.merge_manifests / f"{region}.json"
            if not src_path.is_file():
                continue
            src_manifest = load_manifest(region, args.merge_manifests)
            dst_manifest = manifests_cache[region]
            before_json = json.dumps(dst_manifest, sort_keys=True)
            for entry in src_manifest.get("builds", []):
                upsert_build(dst_manifest, dict(entry))
            if json.dumps(dst_manifest, sort_keys=True) != before_json:
                touched_regions.add(region)

    for res_path in args.result_files:
        if not res_path.is_file():
            logger.error("Result file not found: %s", res_path)
            return 1

        data = json.loads(res_path.read_text(encoding="utf-8"))
        version = data.get("version")
        region = data.get("region")
        if not version:
            logger.error("Result file %s missing 'version'", res_path)
            return 1

        if region and region in manifests_cache:
            manifest = manifests_cache[region]
            matches = [b for b in manifest.get("builds", []) if b.get("version") == version]
            if not matches:
                logger.error("Version %s not found in %s manifest", version, region)
                return 1
            build = matches[0]
        else:
            try:
                region, _, _ = find_build(config, version, args.manifests_dir)
                manifest = manifests_cache[region]
                build = next(b for b in manifest["builds"] if b["version"] == version)
            except (KeyError, StopIteration) as exc:
                logger.error("%s", exc)
                return 1

        build["status"] = "released"
        build["release_tag"] = data.get("release_tag") or version
        build["released_at"] = data.get("released_at")
        for key in ("md5", "sha256", "size_bytes"):
            if data.get(key) is not None:
                build[key] = data[key]

        touched_regions.add(region)
        applied.append({"region": region, "version": version, "release_tag": build["release_tag"]})
        logger.info("Applied result for %s (%s) -> tag %s", version, region, build["release_tag"])

    synced: list[dict[str, Any]] = []
    if args.sync_github:
        repo = config.repository(args.repo)
        gh = GitHubClient(repo)
        try:
            releases = gh.list_releases()
        except GitHubAPIError as exc:
            logger.warning("Could not query GitHub releases for sync (%s)", exc)
            releases = []

        by_tag = {
            r["tag_name"]: r
            for r in releases
            if not r.get("draft", False) and r.get("tag_name")
        }
        for region, manifest in manifests_cache.items():
            for build in manifest.get("builds", []):
                tag = build.get("release_tag") or build["version"]
                rel = by_tag.get(tag)
                if not rel:
                    continue
                changed = False
                if build.get("status") != "released":
                    build["status"] = "released"
                    changed = True
                if build.get("release_tag") != tag:
                    build["release_tag"] = tag
                    changed = True
                if not build.get("released_at"):
                    ts = _normalize_iso_utc(rel.get("published_at") or rel.get("created_at"))
                    if ts:
                        build["released_at"] = ts
                        changed = True
                body = rel.get("body") or ""
                if not build.get("md5"):
                    md5_match = BODY_MD5_RE.search(body)
                    if md5_match and md5_match.group(1).startswith(build["md5_prefix"]):
                        build["md5"] = md5_match.group(1)
                        changed = True
                if not build.get("sha256"):
                    sha_match = BODY_SHA256_RE.search(body)
                    if sha_match:
                        build["sha256"] = sha_match.group(1)
                        changed = True
                if changed:
                    touched_regions.add(region)
                    synced.append({"region": region, "version": build["version"], "release_tag": tag})
                    logger.info("Synced live release %s (%s) into manifest", tag, region)

    if not args.dry_run:
        for region in sorted(touched_regions):
            save_manifest(manifests_cache[region], args.manifests_dir)

    if args.json_output:
        print(
            json.dumps(
                {
                    "applied_count": len(applied),
                    "synced_count": len(synced),
                    "applied": applied,
                    "synced": synced,
                },
                indent=2,
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
