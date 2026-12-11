#!/usr/bin/env python3
"""Regenerate the ordered README.md firmware tables and machine-readable index.json."""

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

from scripts.lib import DEFAULT_CONFIG_PATH, DEFAULT_MANIFESTS_DIR, REPO_ROOT  # noqa: E402
from scripts.lib.config import DeviceConfig, load_config  # noqa: E402
from scripts.lib.log import configure_logging  # noqa: E402
from scripts.lib.manifest import load_all_manifests, sort_builds  # noqa: E402

LATEST_START = "<!-- BEGIN GENERATED: latest -->"
LATEST_END = "<!-- END GENERATED: latest -->"
ARCHIVE_START = "<!-- BEGIN GENERATED: archive -->"
ARCHIVE_END = "<!-- END GENERATED: archive -->"


def _format_gib(size_bytes: int | None) -> str:
    if not size_bytes:
        return "-"
    return f"{size_bytes / (1024 ** 3):.2f} GiB"


def _release_links(repo: str, tag: str, direct_assets: tuple[str, ...]) -> list[str]:
    base = f"https://github.com/{repo}/releases"
    parts = [f"[Release]({base}/tag/{tag})"]
    for asset in direct_assets:
        parts.append(f"[{asset}]({base}/download/{tag}/{asset})")
    return parts


def _build_access_cell(
    build: dict[str, Any],
    config: DeviceConfig,
    repo: str,
) -> str:
    status = build.get("status")
    if status == "released" and build.get("release_tag"):
        return " \u00b7 ".join(_release_links(repo, build["release_tag"], config.direct_assets))
    if status == "unavailable":
        return "Unavailable"
    primary_url = config.mirror_urls(build["version"], build["filename"])[0]
    return f"Queued \u00b7 [Official .tgz]({primary_url})"


def render_latest_table(
    config: DeviceConfig,
    manifests: dict[str, dict[str, Any]],
    repo: str,
) -> str:
    """Render the always-visible Latest Firmware summary table across all regions."""
    lines = [
        "| Region | Latest Version | HyperOS | Android | Build Date | Size | Direct Access |",
        "|---|---|---:|---:|:---:|---:|---|",
    ]
    for region_key, region_cfg in config.regions.items():
        builds = sort_builds(list(manifests.get(region_key, {}).get("builds", [])))
        if not builds:
            lines.append(f"| {region_cfg.name} | - | - | - | - | - | No builds tracked |")
            continue

        newest = builds[0]
        released_builds = [b for b in builds if b.get("status") == "released" and b.get("release_tag")]
        newest_released = released_builds[0] if released_builds else None

        access = _build_access_cell(newest, config, repo)
        if newest.get("status") != "released" and newest_released:
            latest_rel_links = " \u00b7 ".join(
                _release_links(repo, newest_released["release_tag"], config.direct_assets)
            )
            access = f"{access} (latest dump `{newest_released['version']}`: {latest_rel_links})"

        lines.append(
            f"| {region_cfg.name} | `{newest['version']}` | {newest['hyperos']} | "
            f"{newest['android']} | {newest['build_date']} | "
            f"{_format_gib(newest.get('size_bytes'))} | {access} |"
        )
    return "\n".join(lines)


def render_archive_sections(
    config: DeviceConfig,
    manifests: dict[str, dict[str, Any]],
    repo: str,
) -> str:
    """Render per-region collapsible build archives ordered strictly latest-to-oldest."""
    blocks: list[str] = []
    for region_key, region_cfg in config.regions.items():
        builds = sort_builds(list(manifests.get(region_key, {}).get("builds", [])))
        if not builds:
            continue

        released_count = sum(1 for b in builds if b.get("status") == "released")
        latest = builds[0]
        summary_meta = f"{len(builds)} builds"
        if released_count:
            summary_meta = f"{released_count}/{len(builds)} dumped"

        blocks.append("<details>")
        blocks.append(
            f"<summary><strong>{region_cfg.name}</strong> ({region_cfg.code}) - "
            f"{summary_meta}, latest: <code>{latest['version']}</code> ({latest['build_date']})</summary>"
        )
        blocks.append("")
        blocks.append("| Version | HyperOS | Android | Build Date | Size | MD5 | Downloads |")
        blocks.append("|---|---:|---:|:---:|---:|---|---|")

        for build in builds:
            md5_val = build.get("md5")
            md5_display = f"`{md5_val}`" if md5_val else f"`{build['md5_prefix']}...`"
            access = _build_access_cell(build, config, repo)
            blocks.append(
                f"| `{build['version']}` | {build['hyperos']} | {build['android']} | "
                f"{build['build_date']} | {_format_gib(build.get('size_bytes'))} | "
                f"{md5_display} | {access} |"
            )

        blocks.append("")
        blocks.append("</details>")
        blocks.append("")
    return "\n".join(blocks).rstrip()


def replace_marker_block(text: str, start_marker: str, end_marker: str, body: str) -> str:
    """Replace content strictly between `start_marker` and `end_marker`."""
    pattern = re.compile(
        rf"{re.escape(start_marker)}.*?{re.escape(end_marker)}",
        flags=re.DOTALL,
    )
    if not pattern.search(text):
        raise ValueError(f"Missing marker block {start_marker} ... {end_marker}")
    replacement = f"{start_marker}\n{body}\n{end_marker}"
    return pattern.sub(lambda _: replacement, text, count=1)


def build_index_json(
    config: DeviceConfig,
    manifests: dict[str, dict[str, Any]],
    repo: str,
) -> dict[str, Any]:
    """Construct the deterministic machine-readable `index.json` payload."""
    regions_out: dict[str, Any] = {}
    total_builds = 0
    total_released = 0

    for region_key, region_cfg in config.regions.items():
        builds = sort_builds(list(manifests.get(region_key, {}).get("builds", [])))
        entries: list[dict[str, Any]] = []
        latest_released_ver: str | None = None

        for build in builds:
            total_builds += 1
            tag = build.get("release_tag")
            is_released = build.get("status") == "released" and bool(tag)
            if is_released:
                total_released += 1
                if latest_released_ver is None:
                    latest_released_ver = build["version"]
                release_url = f"https://github.com/{repo}/releases/tag/{tag}"
                direct_urls = {
                    asset: f"https://github.com/{repo}/releases/download/{tag}/{asset}"
                    for asset in config.direct_assets
                }
            else:
                release_url = None
                direct_urls = {}

            entries.append(
                {
                    **build,
                    "release_url": release_url,
                    "direct_urls": direct_urls,
                    "mirror_urls": config.mirror_urls(build["version"], build["filename"]),
                }
            )

        regions_out[region_key] = {
            "name": region_cfg.name,
            "code": region_cfg.code,
            "build_count": len(entries),
            "released_count": sum(1 for e in entries if e["status"] == "released"),
            "latest_version": entries[0]["version"] if entries else None,
            "latest_released_version": latest_released_ver,
            "builds": entries,
        }

    return {
        "schema_version": 2,
        "repository": repo,
        "device": {
            "codename": config.codename,
            "name": config.name,
            "soc": config.soc,
        },
        "summary": {
            "total_builds": total_builds,
            "released_builds": total_released,
        },
        "regions": regions_out,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Update README.md firmware tables (latest-to-oldest) and index.json."
    )
    parser.add_argument("--readme", type=Path, default=REPO_ROOT / "README.md")
    parser.add_argument("--index-json", type=Path, default=REPO_ROOT / "index.json")
    parser.add_argument("--repo", help="GitHub repository override (owner/repo).")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--manifests-dir", type=Path, default=DEFAULT_MANIFESTS_DIR)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify README.md and index.json are up to date without modifying them (exits 1 on drift).",
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="update_index")
    config = load_config(args.config)
    repo = config.repository(args.repo)
    manifests = load_all_manifests(config, args.manifests_dir)

    if not args.readme.is_file():
        logger.error("README file not found: %s", args.readme)
        return 1

    current_readme = args.readme.read_text(encoding="utf-8")
    latest_md = render_latest_table(config, manifests, repo)
    archive_md = render_archive_sections(config, manifests, repo)

    updated_readme = replace_marker_block(current_readme, LATEST_START, LATEST_END, latest_md)
    updated_readme = replace_marker_block(updated_readme, ARCHIVE_START, ARCHIVE_END, archive_md)

    index_payload = build_index_json(config, manifests, repo)
    updated_index_json = json.dumps(index_payload, indent=2) + "\n"
    current_index_json = (
        args.index_json.read_text(encoding="utf-8") if args.index_json.is_file() else ""
    )

    readme_changed = updated_readme != current_readme
    index_changed = updated_index_json != current_index_json

    if args.check:
        if readme_changed or index_changed:
            if readme_changed:
                logger.error("%s is out of date with manifests", args.readme)
            if index_changed:
                logger.error("%s is out of date with manifests", args.index_json)
            logger.error("Run 'python3 scripts/update_index.py' to regenerate.")
            return 1
        logger.info("README.md and index.json are up to date")
        return 0

    if not args.dry_run:
        if readme_changed:
            args.readme.write_text(updated_readme, encoding="utf-8")
            logger.info("Updated %s", args.readme)
        else:
            logger.info("No changes to %s", args.readme)

        if index_changed:
            args.index_json.write_text(updated_index_json, encoding="utf-8")
            logger.info("Updated %s", args.index_json)
        else:
            logger.info("No changes to %s", args.index_json)
    else:
        logger.info(
            "Dry run complete (readme_changed=%s, index_changed=%s)",
            readme_changed,
            index_changed,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
