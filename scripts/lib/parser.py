"""Fastboot package filename parser, HyperOS version resolver, and sort key."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from urllib.parse import urlparse

from scripts.lib.config import DeviceConfig

FASTBOOT_FILENAME_RE = re.compile(
    r"^(?P<branch>[a-z0-9_]+)_images_"
    r"(?P<version>(?:OS|V)\d+(?:\.\d+)+\.[A-Z]{6,8})_"
    r"(?P<date>\d{8})\.\d{4}\.\d{2}_"
    r"(?P<android>\d+(?:\.\d+)?)_"
    r"(?P<region_tag>[a-z0-9_]+)_"
    r"(?P<md5_prefix>[0-9a-f]{10})\.tgz$"
)


@dataclass(frozen=True)
class ParsedFastbootPackage:
    """Structured metadata extracted from an official Xiaomi fastboot `.tgz` filename."""

    region: str
    branch: str
    version: str
    build_date: str
    android: str
    hyperos: str
    filename: str
    md5_prefix: str


def extract_filename(url_or_filename: str) -> str:
    """Strip scheme, path, and query parameters to obtain a bare filename."""
    cleaned = url_or_filename.strip()
    if "://" in cleaned:
        parsed = urlparse(cleaned)
        cleaned = parsed.path
    else:
        cleaned = cleaned.split("?", 1)[0]
    return cleaned.rsplit("/", 1)[-1]


def resolve_hyperos_version(version: str, config: DeviceConfig) -> str:
    """Resolve HyperOS display version from firmware version string using configured rules."""
    for rule in config.hyperos_rules:
        if re.search(rule.pattern, version):
            return rule.hyperos
    if version.startswith("V"):
        return "MIUI"
    return "Unknown"


def parse_fastboot_filename(url_or_filename: str, config: DeviceConfig) -> ParsedFastbootPackage:
    """Parse and validate a Xiaomi fastboot `.tgz` filename or URL against `DeviceConfig`."""
    filename = extract_filename(url_or_filename)
    match = FASTBOOT_FILENAME_RE.match(filename)
    if not match:
        raise ValueError(f"Unrecognized fastboot package filename format: {filename}")

    groups = match.groupdict()
    branch = groups["branch"]
    version = groups["version"]

    if not branch.startswith(f"{config.codename}_"):
        raise ValueError(f"Package branch '{branch}' does not match device '{config.codename}'")

    region = config.region_by_branch(branch)
    if not region:
        raise ValueError(f"Unknown region branch '{branch}' in filename: {filename}")

    expected_code = config.regions[region].code
    if not version.endswith(expected_code):
        raise ValueError(
            f"Version '{version}' does not end with expected code '{expected_code}' for region '{region}'"
        )

    raw_date = groups["date"]
    try:
        parsed_date = datetime.strptime(raw_date, "%Y%m%d")
    except ValueError as exc:
        raise ValueError(f"Invalid build date '{raw_date}' in filename: {filename}") from exc

    return ParsedFastbootPackage(
        region=region,
        branch=branch,
        version=version,
        build_date=parsed_date.strftime("%Y-%m-%d"),
        android=groups["android"],
        hyperos=resolve_hyperos_version(version, config),
        filename=filename,
        md5_prefix=groups["md5_prefix"],
    )


def version_sort_key(version: str, build_date: str = "") -> tuple[int, tuple[int, ...], str, str]:
    """Return a sort tuple ordering versions oldest-to-newest (use reverse=True for latest-first)."""
    if version.startswith("OS"):
        family = 2
        numeric_part = version[2:].rsplit(".", 1)[0]
    elif version.startswith("V"):
        family = 1
        numeric_part = version[1:].rsplit(".", 1)[0]
    else:
        family = 0
        numeric_part = ""

    nums: list[int] = []
    for token in numeric_part.split("."):
        if token.isdigit():
            nums.append(int(token))
        else:
            break

    return (family, tuple(nums), build_date, version)
