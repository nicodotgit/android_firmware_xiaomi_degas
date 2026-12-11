"""Atomic manifest I/O, sorting, merging, and schema validation."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from scripts.lib import DEFAULT_MANIFESTS_DIR
from scripts.lib.config import DeviceConfig
from scripts.lib.parser import ParsedFastbootPackage, parse_fastboot_filename, version_sort_key

VALID_STATUSES = {"pending", "released", "unavailable"}
REQUIRED_BUILD_KEYS = {
    "version",
    "build_date",
    "android",
    "hyperos",
    "filename",
    "md5_prefix",
    "md5",
    "sha256",
    "size_bytes",
    "status",
    "release_tag",
    "released_at",
}
MD5_RE = re.compile(r"^[0-9a-f]{32}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def manifest_path(region: str, manifests_dir: Path | None = None) -> Path:
    """Return the path to a region's manifest file."""
    base = manifests_dir or DEFAULT_MANIFESTS_DIR
    return base / f"{region}.json"


def empty_manifest(region: str) -> dict[str, Any]:
    """Construct an empty v2 manifest object for a region."""
    return {
        "schema_version": 2,
        "region": region,
        "builds": [],
    }


def sort_builds(builds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort builds strictly latest-to-oldest in place and return the list."""
    builds.sort(
        key=lambda item: version_sort_key(item.get("version", ""), item.get("build_date", "")),
        reverse=True,
    )
    return builds


def load_manifest(region: str, manifests_dir: Path | None = None) -> dict[str, Any]:
    """Load a region manifest, returning an empty manifest if the file does not exist yet."""
    path = manifest_path(region, manifests_dir)
    if not path.exists():
        return empty_manifest(region)
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_all_manifests(
    config: DeviceConfig,
    manifests_dir: Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Load manifests for all configured regions in config order."""
    return {region: load_manifest(region, manifests_dir) for region in config.regions}


def save_manifest(manifest: dict[str, Any], manifests_dir: Path | None = None) -> Path:
    """Sort builds latest-to-oldest and atomically write a region manifest."""
    region = manifest["region"]
    path = manifest_path(region, manifests_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    sort_builds(manifest["builds"])

    tmp_path = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with tmp_path.open("w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
        fh.write("\n")
    os.replace(tmp_path, path)
    return path


def build_entry_from_parsed(
    parsed: ParsedFastbootPackage,
    *,
    md5: str | None = None,
    sha256: str | None = None,
    size_bytes: int | None = None,
    status: str = "pending",
    release_tag: str | None = None,
    released_at: str | None = None,
) -> dict[str, Any]:
    """Create a schema-v2 manifest build record from a `ParsedFastbootPackage`."""
    return {
        "version": parsed.version,
        "build_date": parsed.build_date,
        "android": parsed.android,
        "hyperos": parsed.hyperos,
        "filename": parsed.filename,
        "md5_prefix": parsed.md5_prefix,
        "md5": md5,
        "sha256": sha256,
        "size_bytes": size_bytes,
        "status": status,
        "release_tag": release_tag,
        "released_at": released_at,
    }


def upsert_build(manifest: dict[str, Any], entry: dict[str, Any]) -> bool:
    """Insert a new build or enrich missing metadata on an existing entry.

    Returns True if a new build was inserted, False if it already existed.
    """
    for existing in manifest["builds"]:
        if existing["version"] == entry["version"]:
            for field in ("md5", "sha256", "size_bytes"):
                if existing.get(field) is None and entry.get(field) is not None:
                    existing[field] = entry[field]
            return False
    manifest["builds"].append(entry)
    sort_builds(manifest["builds"])
    return True


def find_build(
    config: DeviceConfig,
    version: str,
    manifests_dir: Path | None = None,
) -> tuple[str, dict[str, Any], dict[str, Any]]:
    """Find a build by version across all configured regional manifests."""
    for region in config.regions:
        manifest = load_manifest(region, manifests_dir)
        for build in manifest.get("builds", []):
            if build.get("version") == version:
                return region, manifest, build
    raise KeyError(f"Version '{version}' not found in any manifest")


def validate_manifest_data(
    manifest: dict[str, Any],
    expected_region: str,
    config: DeviceConfig,
) -> list[str]:
    """Validate a loaded manifest dict and return a list of error strings (empty if valid)."""
    errors: list[str] = []

    if manifest.get("schema_version") != 2:
        errors.append(f"{expected_region}: schema_version must be 2")
    if manifest.get("region") != expected_region:
        errors.append(
            f"{expected_region}: manifest region '{manifest.get('region')}' != '{expected_region}'"
        )

    builds = manifest.get("builds")
    if not isinstance(builds, list):
        errors.append(f"{expected_region}: 'builds' must be a list")
        return errors

    seen_versions: set[str] = set()
    for idx, build in enumerate(builds):
        label = f"{expected_region}[{idx}]"
        if not isinstance(build, dict):
            errors.append(f"{label}: entry must be an object")
            continue

        missing = REQUIRED_BUILD_KEYS - set(build.keys())
        extra = set(build.keys()) - REQUIRED_BUILD_KEYS
        if missing:
            errors.append(f"{label}: missing keys {sorted(missing)}")
        if extra:
            errors.append(f"{label}: unexpected keys {sorted(extra)}")

        version = build.get("version", "")
        if version in seen_versions:
            errors.append(f"{label}: duplicate version '{version}'")
        seen_versions.add(version)

        filename = build.get("filename", "")
        try:
            parsed = parse_fastboot_filename(filename, config)
        except ValueError as exc:
            errors.append(f"{label}: {exc}")
            parsed = None

        if parsed:
            if parsed.region != expected_region:
                errors.append(
                    f"{label}: filename region '{parsed.region}' != manifest '{expected_region}'"
                )
            if parsed.version != version:
                errors.append(f"{label}: version '{version}' != filename '{parsed.version}'")
            if parsed.build_date != build.get("build_date"):
                errors.append(
                    f"{label}: build_date '{build.get('build_date')}' != filename '{parsed.build_date}'"
                )
            if parsed.android != build.get("android"):
                errors.append(
                    f"{label}: android '{build.get('android')}' != filename '{parsed.android}'"
                )
            if parsed.hyperos != build.get("hyperos"):
                errors.append(
                    f"{label}: hyperos '{build.get('hyperos')}' != rule '{parsed.hyperos}'"
                )
            if parsed.md5_prefix != build.get("md5_prefix"):
                errors.append(
                    f"{label}: md5_prefix '{build.get('md5_prefix')}' != '{parsed.md5_prefix}'"
                )

        md5 = build.get("md5")
        if md5 is not None:
            if not isinstance(md5, str) or not MD5_RE.match(md5):
                errors.append(f"{label}: invalid md5 '{md5}'")
            elif not md5.startswith(build.get("md5_prefix", "")):
                errors.append(
                    f"{label}: md5 '{md5}' does not start with md5_prefix '{build.get('md5_prefix')}'"
                )

        sha256 = build.get("sha256")
        if sha256 is not None and (not isinstance(sha256, str) or not SHA256_RE.match(sha256)):
            errors.append(f"{label}: invalid sha256 '{sha256}'")

        size_bytes = build.get("size_bytes")
        invalid_size = (
            isinstance(size_bytes, bool)
            or not isinstance(size_bytes, int)
            or size_bytes <= 0
        )
        if size_bytes is not None and invalid_size:
            errors.append(f"{label}: size_bytes must be a positive integer or null")

        status = build.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"{label}: invalid status '{status}'")

        release_tag = build.get("release_tag")
        released_at = build.get("released_at")
        if status == "released":
            if not release_tag:
                errors.append(f"{label}: released build must define release_tag")
            if not released_at or not ISO_UTC_RE.match(str(released_at)):
                errors.append(f"{label}: released build must have UTC ISO-8601 released_at")
        elif released_at is not None and not ISO_UTC_RE.match(str(released_at)):
            errors.append(f"{label}: invalid released_at '{released_at}'")

    expected_order = [
        b.get("version")
        for b in sorted(
            builds,
            key=lambda item: version_sort_key(item.get("version", ""), item.get("build_date", "")),
            reverse=True,
        )
    ]
    actual_order = [b.get("version") for b in builds]
    if actual_order != expected_order:
        errors.append(f"{expected_region}: builds are not sorted strictly latest-to-oldest")

    return errors
