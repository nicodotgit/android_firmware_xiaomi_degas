"""Tests for download verification and corrupt archive rejection."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from scripts import download_firmware
from scripts.lib.config import load_config
from scripts.lib.manifest import build_entry_from_parsed, empty_manifest, save_manifest
from scripts.lib.parser import parse_fastboot_filename


def test_verify_archive_integrity_success_and_corruption_cleanup(tmp_path: Path) -> None:
    payload = b"xiaomi-fastboot-test-archive-payload" * 1024
    expected_md5 = hashlib.md5(payload).hexdigest()
    expected_sha256 = hashlib.sha256(payload).hexdigest()

    good_file = tmp_path / "good.tgz"
    good_file.write_bytes(payload)
    md5_hex, sha256_hex, size = download_firmware.verify_archive_integrity(
        good_file,
        expected_prefix=expected_md5[:10],
        expected_md5=expected_md5,
        expected_size=len(payload),
    )
    assert md5_hex == expected_md5
    assert sha256_hex == expected_sha256
    assert size == len(payload)
    assert good_file.exists()

    corrupt_file = tmp_path / "corrupt.tgz"
    corrupt_file.write_bytes(payload)
    with pytest.raises(ValueError, match="MD5 prefix mismatch"):
        download_firmware.verify_archive_integrity(
            corrupt_file,
            expected_prefix="0000000000",
        )
    assert not corrupt_file.exists()


def test_download_cli_aborts_on_md5_prefix_mismatch(tmp_path: Path, monkeypatch) -> None:
    config = load_config()
    manifests_dir = tmp_path / "manifests"
    manifests_dir.mkdir()
    for region in config.regions:
        save_manifest(empty_manifest(region), manifests_dir)

    filename = "degas_ru_global_images_OS3.0.304.0.WNERUXM_20261020.0000.00_16.0_ru_d088d5ae5f.tgz"
    parsed = parse_fastboot_filename(filename, config)
    m = empty_manifest("ru")
    m["builds"].append(build_entry_from_parsed(parsed))
    save_manifest(m, manifests_dir)

    def _fake_download(url: str, dest: Path, **kwargs) -> None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"corrupt-bytes-not-matching-d088d5ae5f")

    monkeypatch.setattr(download_firmware, "download_file_urllib", _fake_download)

    out_dir = tmp_path / "dl"
    rc = download_firmware.main(
        [
            "OS3.0.304.0.WNERUXM",
            "-o",
            str(out_dir),
            "--url",
            "https://example.invalid/" + filename,
            "--no-aria2",
            "--manifests-dir",
            str(manifests_dir),
        ]
    )
    assert rc == 1
    assert not (out_dir / filename).exists()
