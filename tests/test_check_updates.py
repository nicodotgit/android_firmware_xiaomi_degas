"""Tests for dual-source update discovery in scripts/check_updates.py."""

from __future__ import annotations

import json
from pathlib import Path

from scripts import check_updates
from scripts.lib.manifest import empty_manifest, load_manifest, save_manifest

MI_COMMUNITY_FIXTURE = {
    "code": 0,
    "data": [
        {
            "key": "degas_dc_global_global_F",
            "package_url": (
                "https://ultimateota.d.miui.com/OS3.0.304.0.WNEMIDC/"
                "degas_dc_global_images_OS3.0.304.0.WNEMIDC_20261020.0000.00_16.0_global_dc_339bf3af5f.tgz"
                "?t=123&s=abc"
            ),
        },
        {
            "key": "rothko_dc_global_global_F",
            "package_url": (
                "https://ultimateota.d.miui.com/OS3.0.304.0.WNNMIDC/"
                "rothko_dc_global_images_OS3.0.304.0.WNNMIDC_20261020.0000.00_16.0_global_dc_aaaaaaaaaa.tgz"
            ),
        },
    ],
}

TRACKER_YML_FIXTURE = (
    "- branch: Stable\n"
    "  codename: degas_id_global\n"
    "  link: https://cdnorg.d.miui.com/OS3.0.305.0.WNEIDXM/"
    "degas_id_global_images_OS3.0.305.0.WNEIDXM_20260928.0000.00_16.0_id_d11ac9d4cc.tgz\n"
    "  method: Fastboot\n"
    "- branch: Stable\n"
    "  codename: degas_tr_global\n"
    "  link: https://cdnorg.d.miui.com/OS3.0.304.0.WNETRXM/"
    "degas_tr_global_images_OS3.0.304.0.WNETRXM_20261020.0000.00_16.0_tr_66236300f5.tgz\n"
    "  method: Fastboot\n"
    "- branch: Stable\n"
    "  codename: degas_eea_global\n"
    "  link: https://cdnorg.d.miui.com/OS4.0.2.0.XNEEUXM/"
    "degas_eea_global-ota_full-OS4.0.2.0.XNEEUXM-user-17.0-bdf04f57d5.zip\n"
    "  method: Recovery\n"
)

TRACKER_RSS_FIXTURE = (
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<rss version="2.0"><channel><item>\n'
    "<title>MIUI OS3.0.306.0.WNEEUXM Fastboot update</title>\n"
    "<link>https://cdnorg.d.miui.com/OS3.0.306.0.WNEEUXM/"
    "degas_eea_global_images_OS3.0.306.0.WNEEUXM_20260916.0000.00_16.0_eea_be2619498d.tgz</link>\n"
    "</item></channel></rss>\n"
)


def test_check_updates_discovers_all_sources_and_deduplicates(
    tmp_path: Path,
    monkeypatch,
    capsys,
) -> None:
    manifests_dir = tmp_path / "manifests"
    manifests_dir.mkdir()
    for region in ("global", "eea", "global_dc", "id", "ru", "tw", "tr"):
        save_manifest(empty_manifest(region), manifests_dir)

    monkeypatch.setattr(
        check_updates,
        "fetch_json",
        lambda url, **kwargs: MI_COMMUNITY_FIXTURE,
    )

    def _fake_fetch_text(url: str, **kwargs) -> str:
        if url.endswith(".yml"):
            return TRACKER_YML_FIXTURE
        if url.endswith(".xml"):
            return TRACKER_RSS_FIXTURE
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr(check_updates, "fetch_text", _fake_fetch_text)
    monkeypatch.setattr(check_updates, "head_probe", lambda url, **kwargs: (200, 7_500_000_000))

    rc = check_updates.main(["--manifests-dir", str(manifests_dir), "--json"])
    assert rc == 0

    out = json.loads(capsys.readouterr().out)
    assert out["added_count"] == 4
    assert out["updated_regions"] == ["eea", "global_dc", "id", "tr"]

    assert load_manifest("global_dc", manifests_dir)["builds"][0]["version"] == "OS3.0.304.0.WNEMIDC"
    assert load_manifest("id", manifests_dir)["builds"][0]["version"] == "OS3.0.305.0.WNEIDXM"
    assert load_manifest("tr", manifests_dir)["builds"][0]["version"] == "OS3.0.304.0.WNETRXM"
    assert load_manifest("eea", manifests_dir)["builds"][0]["version"] == "OS3.0.306.0.WNEEUXM"

    # Re-running must be a no-op with 0 new additions.
    rc2 = check_updates.main(["--manifests-dir", str(manifests_dir), "--json"])
    assert rc2 == 0
    out2 = json.loads(capsys.readouterr().out)
    assert out2["added_count"] == 0
