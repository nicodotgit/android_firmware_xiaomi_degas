#!/usr/bin/env python3
"""Atomically create, upload, verify, and publish a GitHub Release for a firmware dump."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.lib import DEFAULT_CONFIG_PATH, DEFAULT_MANIFESTS_DIR  # noqa: E402
from scripts.lib.config import DeviceConfig, load_config  # noqa: E402
from scripts.lib.github_api import GitHubAPIError, GitHubClient  # noqa: E402
from scripts.lib.log import configure_logging  # noqa: E402
from scripts.lib.manifest import find_build  # noqa: E402


def _format_bytes(size_bytes: int | None) -> str:
    if size_bytes is None:
        return "-"
    gib = size_bytes / (1024 ** 3)
    return f"{gib:.2f} GiB ({size_bytes:,} bytes)"


def render_release_notes(
    config: DeviceConfig,
    region_key: str,
    build: dict[str, Any],
    *,
    md5: str | None,
    sha256: str | None,
    size_bytes: int | None,
    source_url: str | None,
    asset_count: int,
) -> str:
    """Render clean, emoji-free Markdown release notes for a firmware release."""
    region_name = config.regions[region_key].name
    version = build["version"]
    source_host = urlparse(source_url).netloc if source_url else "-"

    lines = [
        f"## {config.name} ({config.codename}) - {region_name}",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Version | `{version}` |",
        f"| Region | {region_name} (`{region_key}`) |",
        f"| HyperOS | {build['hyperos']} |",
        f"| Android | {build['android']} |",
        f"| Build Date | {build['build_date']} |",
        f"| Archive Filename | `{build['filename']}` |",
        f"| Archive Size | {_format_bytes(size_bytes)} |",
        f"| Archive MD5 | `{md5 or '-'}` |",
        f"| Archive SHA-256 | `{sha256 or '-'}` |",
        f"| Source Mirror | {source_host} |",
        f"| Release Assets | {asset_count} |",
        "",
        "### Reconstruct Flashable Fastboot Directory",
        "",
        "Files larger than 2 GiB (such as `super.img`) are split into `.partNN` release assets.",
        "`layout.json` preserves original directory structure and `SHA256SUMS` provides checksums.",
        "",
        "```bash",
        f"./fwdump restore {version} -o ./degas_rom",
        "```",
        "",
        "To download a single partition image directly:",
        "",
        "```bash",
        f"./fwdump restore {version} --only boot.img,init_boot.img --flat -o ./images",
        "```",
        "",
        "> Anti-rollback notice: inspect `anti_version.txt` before flashing. "
        "Downgrading past the device anti-rollback index can permanently brick the device.",
    ]
    return "\n".join(lines) + "\n"


def publish_release_from_assets(
    assets_dir: Path,
    *,
    config: DeviceConfig,
    manifests_dir: Path,
    version: str,
    repo: str,
    md5: str | None = None,
    sha256: str | None = None,
    size_bytes: int | None = None,
    source_url: str | None = None,
    force: bool = False,
    dry_run: bool = False,
    client: GitHubClient | None = None,
    logger: Any = None,
) -> dict[str, Any]:
    """Upload assets to a draft release, verify every asset size, and publish."""
    region_key, _, build = find_build(config, version, manifests_dir)
    if not assets_dir.is_dir():
        raise FileNotFoundError(f"Assets directory not found: {assets_dir}")

    local_files = sorted([p for p in assets_dir.iterdir() if p.is_file()], key=lambda p: p.name)
    if not local_files:
        raise ValueError(f"No asset files found in {assets_dir}")
    if not (assets_dir / "layout.json").is_file() or not (assets_dir / "SHA256SUMS").is_file():
        raise ValueError("Assets directory must include layout.json and SHA256SUMS")

    final_md5 = md5 or build.get("md5")
    final_sha256 = sha256 or build.get("sha256")
    final_size = size_bytes or build.get("size_bytes")

    tag = version
    title = f"{version} ({config.regions[region_key].name})"
    notes = render_release_notes(
        config,
        region_key,
        build,
        md5=final_md5,
        sha256=final_sha256,
        size_bytes=final_size,
        source_url=source_url,
        asset_count=len(local_files),
    )

    if dry_run:
        return {
            "region": region_key,
            "version": version,
            "release_tag": tag,
            "released_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "md5": final_md5,
            "sha256": final_sha256,
            "size_bytes": final_size,
            "asset_count": len(local_files),
            "dry_run": True,
        }

    gh = client or GitHubClient(repo)
    if not gh.token:
        raise RuntimeError("No GitHub token found (set GITHUB_TOKEN or GH_TOKEN)")

    existing = gh.get_release_by_tag(tag, include_drafts=True)
    if existing:
        if not existing.get("draft", False):
            if not force:
                if logger:
                    logger.info("Release %s is already published; skipping upload", tag)
                return {
                    "region": region_key,
                    "version": version,
                    "release_tag": tag,
                    "released_at": (existing.get("published_at") or existing.get("created_at"))[:19] + "Z",
                    "md5": final_md5,
                    "sha256": final_sha256,
                    "size_bytes": final_size,
                    "asset_count": len(existing.get("assets", [])),
                }
            gh.delete_release(existing["id"])
        else:
            if logger:
                logger.warning("Removing stale draft release for %s before re-upload", tag)
            gh.delete_release(existing["id"])

    draft_release = gh.create_release(tag, title, notes, draft=True)
    release_id = draft_release["id"]

    try:
        for idx, asset_path in enumerate(local_files, 1):
            if logger:
                logger.info("Uploading asset %d/%d: %s", idx, len(local_files), asset_path.name)
            gh.upload_asset(draft_release, asset_path)

        verified = gh.get_release(release_id)
        remote_sizes = {a["name"]: a["size"] for a in verified.get("assets", [])}
        expected_sizes = {p.name: p.stat().st_size for p in local_files}
        if remote_sizes != expected_sizes:
            missing = sorted(set(expected_sizes) - set(remote_sizes))
            mismatched = [
                name for name in expected_sizes if remote_sizes.get(name) != expected_sizes[name]
            ]
            raise RuntimeError(
                f"Uploaded asset verification failed (missing={missing}, mismatched={mismatched})"
            )

        published = gh.update_release(release_id, draft=False)
    except Exception:
        if logger:
            logger.error("Upload failed for draft release %s (id=%s); cleaning up draft", tag, release_id)
        try:
            gh.delete_release(release_id)
        except GitHubAPIError:
            pass
        raise

    released_at = (published.get("published_at") or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    if len(released_at) > 20:
        released_at = released_at[:19] + "Z"

    return {
        "region": region_key,
        "version": version,
        "release_tag": tag,
        "released_at": released_at,
        "md5": final_md5,
        "sha256": final_sha256,
        "size_bytes": final_size,
        "asset_count": len(local_files),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Publish staged firmware assets as a verified GitHub Release."
    )
    parser.add_argument("assets_dir", type=Path, help="Directory of extracted assets + layout.json.")
    parser.add_argument("--version", required=True, help="Firmware version tag (e.g., OS3.0.305.0.WNEIDXM).")
    parser.add_argument("--md5", help="Full 32-char MD5 checksum of the source .tgz archive.")
    parser.add_argument("--sha256", help="Full 64-char SHA-256 checksum of the source .tgz archive.")
    parser.add_argument("--size-bytes", type=int, help="Source .tgz archive size in bytes.")
    parser.add_argument("--source-url", help="Mirror URL used to download the source .tgz.")
    parser.add_argument("--repo", help="Target GitHub repository (owner/repo).")
    parser.add_argument("--result-out", type=Path, help="Write JSON result summary for apply_results.py.")
    parser.add_argument("--force", action="store_true", help="Replace an existing published release.")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--manifests-dir", type=Path, default=DEFAULT_MANIFESTS_DIR)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="publish_release")
    config = load_config(args.config)
    repo = config.repository(args.repo)

    try:
        result = publish_release_from_assets(
            args.assets_dir,
            config=config,
            manifests_dir=args.manifests_dir,
            version=args.version,
            repo=repo,
            md5=args.md5,
            sha256=args.sha256,
            size_bytes=args.size_bytes,
            source_url=args.source_url,
            force=args.force,
            dry_run=args.dry_run,
            logger=logger,
        )
    except Exception as exc:
        logger.error("Failed to publish release %s: %s", args.version, exc)
        return 1

    if args.result_out and not args.dry_run:
        args.result_out.parent.mkdir(parents=True, exist_ok=True)
        args.result_out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    logger.info("Published release %s (%d assets) to %s", result["release_tag"], result["asset_count"], repo)
    if args.json_output:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
