"""Tests for two-tier priority preemption planning in scripts/plan_dumps.py."""

from __future__ import annotations

from scripts.lib.config import load_config
from scripts.lib.manifest import build_entry_from_parsed, empty_manifest
from scripts.lib.parser import parse_fastboot_filename
from scripts.plan_dumps import plan_dump_queue


def _make_build(config, filename: str, status: str = "pending"):
    parsed = parse_fastboot_filename(filename, config)
    return build_entry_from_parsed(
        parsed,
        status=status,
        release_tag=parsed.version if status == "released" else None,
        released_at="2026-10-20T00:00:00Z" if status == "released" else None,
        md5=f"{parsed.md5_prefix}{'0' * 22}" if status == "released" else None,
    )


def test_latest_per_region_preempts_older_backfill() -> None:
    config = load_config()
    manifests = {r: empty_manifest(r) for r in config.regions}

    # Seed older pending builds in global and eea, plus a brand-new EEA release.
    manifests["global"]["builds"] = [
        _make_build(
            config,
            "degas_global_images_OS3.0.305.0.WNEMIXM_20260916.0000.00_16.0_global_dfdcd114cb.tgz",
            status="released",
        ),
        _make_build(
            config,
            "degas_global_images_OS3.0.303.0.WNEMIXM_20260806.0000.00_16.0_global_f26ce211e9.tgz",
            status="pending",
        ),
        _make_build(
            config,
            "degas_global_images_OS1.0.6.0.UNEMIXM_20240912.0000.00_14.0_global_6bd26d7e00.tgz",
            status="pending",
        ),
    ]
    manifests["eea"]["builds"] = [
        _make_build(
            config,
            "degas_eea_global_images_OS4.0.2.0.XNEEUXM_20261201.0000.00_17.0_eea_bdf04f57d5.tgz",
            status="pending",
        ),
        _make_build(
            config,
            "degas_eea_global_images_OS3.0.306.0.WNEEUXM_20260916.0000.00_16.0_eea_be2619498d.tgz",
            status="released",
        ),
    ]
    manifests["id"]["builds"] = [
        _make_build(
            config,
            "degas_id_global_images_OS3.0.305.0.WNEIDXM_20260928.0000.00_16.0_id_d11ac9d4cc.tgz",
            status="pending",
        ),
        _make_build(
            config,
            "degas_id_global_images_OS1.0.3.0.UNEIDXM_20240801.0000.00_14.0_id_95466f1030.tgz",
            status="pending",
        ),
    ]

    queue = plan_dump_queue(config, manifests, max_jobs=4)
    versions = [q["version"] for q in queue]
    tiers = [q["tier"] for q in queue]

    # Tier 1 latest-per-region (OS4.0.2.0.XNEEUXM and OS3.0.305.0.WNEIDXM) must come first.
    assert versions[:2] == ["OS4.0.2.0.XNEEUXM", "OS3.0.305.0.WNEIDXM"]
    assert tiers[:2] == ["latest", "latest"]
    # Tier 2 historical backfill fills remaining slots newest-first.
    assert versions[2:] == ["OS3.0.303.0.WNEMIXM", "OS1.0.6.0.UNEMIXM"]
    assert tiers[2:] == ["backfill", "backfill"]


def test_reconciles_draft_vs_published_releases() -> None:
    config = load_config()
    manifests = {r: empty_manifest(r) for r in config.regions}
    manifests["ru"]["builds"] = [
        _make_build(
            config,
            "degas_ru_global_images_OS3.0.304.0.WNERUXM_20261020.0000.00_16.0_ru_d088d5ae5f.tgz",
            status="pending",
        ),
        _make_build(
            config,
            "degas_ru_global_images_OS3.0.303.0.WNERUXM_20260811.0000.00_16.0_ru_5c99f9fb4c.tgz",
            status="pending",
        ),
    ]

    # Suppose OS3.0.304 is already published on GitHub even if manifest lagged, while OS3.0.303 is a draft.
    queue = plan_dump_queue(
        config,
        manifests,
        published_tags={"OS3.0.304.0.WNERUXM"},
        max_jobs=5,
    )
    assert [q["version"] for q in queue] == ["OS3.0.303.0.WNERUXM"]
