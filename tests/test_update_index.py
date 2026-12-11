"""Tests for ordered README.md and index.json generation in scripts/update_index.py."""

from __future__ import annotations

import json
import re
from pathlib import Path

from scripts import update_index
from scripts.lib import REPO_ROOT
from scripts.lib.config import load_config
from scripts.lib.manifest import build_entry_from_parsed, empty_manifest, save_manifest
from scripts.lib.parser import parse_fastboot_filename

EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")


def test_real_readme_is_synced_and_emoji_free() -> None:
    rc = update_index.main(["--check"])
    assert rc == 0

    readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert not EMOJI_RE.search(readme_text)


def test_archive_is_ordered_latest_to_oldest_and_check_detects_drift(tmp_path: Path) -> None:
    config = load_config()
    manifests_dir = tmp_path / "manifests"
    manifests_dir.mkdir()
    for region in config.regions:
        save_manifest(empty_manifest(region), manifests_dir)

    eea = empty_manifest("eea")
    older = build_entry_from_parsed(
        parse_fastboot_filename(
            "degas_eea_global_images_OS3.0.4.0.WNEEUXM_20251126.0000.00_16.0_eea_ea39769fd6.tgz",
            config,
        ),
        status="released",
        release_tag="OS3.0.4.0.WNEEUXM",
        released_at="2025-12-01T00:00:00Z",
        md5="ea39769fd6" + "0" * 22,
        size_bytes=8_000_000_000,
    )
    newer = build_entry_from_parsed(
        parse_fastboot_filename(
            "degas_eea_global_images_OS3.0.306.0.WNEEUXM_20260916.0000.00_16.0_eea_be2619498d.tgz",
            config,
        ),
        status="released",
        release_tag="OS3.0.306.0.WNEEUXM",
        released_at="2026-10-14T03:06:41Z",
        md5="be2619498d" + "0" * 22,
        size_bytes=8_380_000_000,
    )
    eea["builds"].extend([older, newer])
    save_manifest(eea, manifests_dir)

    readme = tmp_path / "README.md"
    readme.write_text(
        "# Test\n"
        f"{update_index.LATEST_START}\nold\n{update_index.LATEST_END}\n\n"
        f"{update_index.ARCHIVE_START}\nold\n{update_index.ARCHIVE_END}\n",
        encoding="utf-8",
    )
    index_json = tmp_path / "index.json"

    # Drift detected before regeneration.
    assert (
        update_index.main(
            [
                "--readme",
                str(readme),
                "--index-json",
                str(index_json),
                "--manifests-dir",
                str(manifests_dir),
                "--check",
            ]
        )
        == 1
    )

    assert (
        update_index.main(
            [
                "--readme",
                str(readme),
                "--index-json",
                str(index_json),
                "--manifests-dir",
                str(manifests_dir),
            ]
        )
        == 0
    )

    content = readme.read_text(encoding="utf-8")
    assert content.index("OS3.0.306.0.WNEEUXM") < content.index("OS3.0.4.0.WNEEUXM")
    assert "releases/download/OS3.0.306.0.WNEEUXM/boot.img" in content
    assert "releases/download/OS3.0.306.0.WNEEUXM/init_boot.img" in content
    assert "releases/download/OS3.0.306.0.WNEEUXM/SHA256SUMS" in content

    parsed_index = json.loads(index_json.read_text(encoding="utf-8"))
    assert parsed_index["regions"]["eea"]["latest_version"] == "OS3.0.306.0.WNEEUXM"
    assert [b["version"] for b in parsed_index["regions"]["eea"]["builds"]] == [
        "OS3.0.306.0.WNEEUXM",
        "OS3.0.4.0.WNEEUXM",
    ]

    # Running --check now must pass cleanly.
    assert (
        update_index.main(
            [
                "--readme",
                str(readme),
                "--index-json",
                str(index_json),
                "--manifests-dir",
                str(manifests_dir),
                "--check",
            ]
        )
        == 0
    )
