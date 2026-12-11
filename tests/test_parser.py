"""Tests for fastboot filename parsing, HyperOS rules, and version sorting."""

from __future__ import annotations

import pytest

from scripts.lib.config import load_config
from scripts.lib.manifest import load_all_manifests, validate_manifest_data
from scripts.lib.parser import (
    parse_fastboot_filename,
    resolve_hyperos_version,
    version_sort_key,
)


def test_parse_all_real_manifest_builds() -> None:
    config = load_config()
    manifests = load_all_manifests(config)
    total = 0
    for region, manifest in manifests.items():
        errors = validate_manifest_data(manifest, region, config)
        assert errors == [], f"Validation errors in {region}: {errors}"
        for build in manifest["builds"]:
            parsed = parse_fastboot_filename(build["filename"], config)
            assert parsed.region == region
            assert parsed.version == build["version"]
            assert parsed.build_date == build["build_date"]
            assert parsed.android == build["android"]
            assert parsed.hyperos == build["hyperos"]
            assert parsed.md5_prefix == build["md5_prefix"]
            total += 1
    assert total == 122


def test_parse_url_strips_query_and_parses_global_dc() -> None:
    config = load_config()
    url = (
        "https://ultimateota.d.miui.com/OS3.0.304.0.WNEMIDC/"
        "degas_dc_global_images_OS3.0.304.0.WNEMIDC_20261020.0000.00_16.0_global_dc_339bf3af5f.tgz"
        "?t=1796952213&s=5db7edee99c0239eae37986cb6607de4"
    )
    parsed = parse_fastboot_filename(url, config)
    assert parsed.region == "global_dc"
    assert parsed.version == "OS3.0.304.0.WNEMIDC"
    assert parsed.hyperos == "3.1"
    assert parsed.android == "16.0"
    assert parsed.build_date == "2026-10-20"
    assert parsed.md5_prefix == "339bf3af5f"


@pytest.mark.parametrize(
    ("version", "expected"),
    [
        ("OS1.0.12.0.UNEEUXM", "1.0"),
        ("OS2.0.5.0.VNEEUXM", "2.0"),
        ("OS2.0.105.0.VNEEUXM", "2.1"),
        ("OS2.0.207.0.VNEEUXM", "2.2"),
        ("OS3.0.9.0.WNEEUXM", "3.0"),
        ("OS3.0.306.0.WNEEUXM", "3.1"),
        ("OS4.0.2.0.XNEEUXM", "4.0"),
        ("OS4.0.401.0.XNEEUXM", "4.1"),
    ],
)
def test_hyperos_rules(version: str, expected: str) -> None:
    config = load_config()
    assert resolve_hyperos_version(version, config) == expected


@pytest.mark.parametrize(
    "bad_filename",
    [
        "rothko_global_images_OS3.0.303.0.WNNMIXM_20260806.0000.00_16.0_global_f26ce211e9.tgz",
        "degas_eea_global_images_OS3.0.306.0.WNEMIXM_20260916.0000.00_16.0_eea_be2619498d.tgz",
        "degas_eea_global-ota_full-OS4.0.2.0.XNEEUXM-user-17.0-bdf04f57d5.zip",
        "not_a_valid_package.tgz",
    ],
)
def test_rejects_invalid_or_other_device_packages(bad_filename: str) -> None:
    config = load_config()
    with pytest.raises(ValueError):
        parse_fastboot_filename(bad_filename, config)


def test_version_sort_key_orders_latest_to_oldest() -> None:
    versions = [
        ("OS1.0.9.0.UNEEUXM", "2024-09-01"),
        ("OS2.0.208.0.VNEEUXM", "2025-12-17"),
        ("OS3.0.9.0.WNEEUXM", "2026-02-04"),
        ("OS3.0.306.0.WNEEUXM", "2026-09-16"),
        ("OS1.0.12.0.UNEEUXM", "2024-11-15"),
        ("OS3.0.4.0.WNEEUXM", "2025-11-26"),
        ("OS4.0.2.0.XNEEUXM", "2026-12-01"),
    ]
    ordered = [
        ver
        for ver, _ in sorted(
            versions,
            key=lambda item: version_sort_key(item[0], item[1]),
            reverse=True,
        )
    ]
    assert ordered == [
        "OS4.0.2.0.XNEEUXM",
        "OS3.0.306.0.WNEEUXM",
        "OS3.0.9.0.WNEEUXM",
        "OS3.0.4.0.WNEEUXM",
        "OS2.0.208.0.VNEEUXM",
        "OS1.0.12.0.UNEEUXM",
        "OS1.0.9.0.UNEEUXM",
    ]
