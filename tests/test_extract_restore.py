"""Round-trip integration tests for extract_firmware.py and restore_firmware.py."""

from __future__ import annotations

import json
import os
import tarfile
from pathlib import Path

from scripts import extract_firmware, restore_firmware


def _build_synthetic_fastboot_tgz(tgz_path: Path, root_name: str) -> dict[str, bytes]:
    """Create a nested synthetic fastboot `.tgz` archive and return expected relative files."""
    files = {
        "flash_all.sh": b"#!/bin/sh\nfastboot flash boot images/boot.img\n",
        "images/boot.img": os.urandom(64 * 1024),
        "images/init_boot.img": os.urandom(32 * 1024),
        "images/download_agent/DA_BR.bin": b"DA_AGENT_BINARY_DATA" * 200,
        "images/super.img": os.urandom(2_500_000),  # 2.5 MB -> splits into 3 chunks at 1 MB
    }

    src_root = tgz_path.parent / "src" / root_name
    for rel, content in files.items():
        target = src_root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        if rel.endswith(".sh"):
            os.chmod(target, 0o755)

    with tarfile.open(tgz_path, "w:gz") as tf:
        tf.add(src_root, arcname=root_name)

    return files


def test_extract_split_and_restore_round_trip(tmp_path: Path) -> None:
    root_name = "degas_ru_global_images_OS3.0.304.0.WNERUXM_16.0"
    tgz_path = (
        tmp_path
        / "degas_ru_global_images_OS3.0.304.0.WNERUXM_20261020.0000.00_16.0_ru_d088d5ae5f.tgz"
    )
    expected_files = _build_synthetic_fastboot_tgz(tgz_path, root_name)

    assets_dir = tmp_path / "assets"
    rc = extract_firmware.main(
        [
            str(tgz_path),
            "-o",
            str(assets_dir),
            "--split-bytes",
            "1048576",
        ]
    )
    assert rc == 0

    assert (assets_dir / "layout.json").is_file()
    assert (assets_dir / "file_structure.txt").is_file()
    assert (assets_dir / "SHA256SUMS").is_file()
    assert (assets_dir / "super.img.part00").is_file()
    assert (assets_dir / "super.img.part01").is_file()
    assert (assets_dir / "super.img.part02").is_file()
    assert not (assets_dir / "super.img").exists()

    layout = json.loads((assets_dir / "layout.json").read_text(encoding="utf-8"))
    assert layout["root_dir"] == root_name
    assert layout["version"] == "OS3.0.304.0.WNERUXM"

    # Full restoration from staged assets directory
    restored_root = tmp_path / "restored"
    rc_restore = restore_firmware.main(
        [
            "--from-dir",
            str(assets_dir),
            "-o",
            str(restored_root),
        ]
    )
    assert rc_restore == 0

    for rel, expected_bytes in expected_files.items():
        restored_file = restored_root / root_name / rel
        assert restored_file.is_file(), f"Missing restored file: {restored_file}"
        assert restored_file.read_bytes() == expected_bytes
        if rel.endswith(".sh"):
            assert os.access(restored_file, os.X_OK)

    # Selective flat extraction (--only boot.img --flat)
    flat_dir = tmp_path / "flat_boot"
    rc_only = restore_firmware.main(
        [
            "--from-dir",
            str(assets_dir),
            "--only",
            "boot.img",
            "--flat",
            "-o",
            str(flat_dir),
        ]
    )
    assert rc_only == 0
    assert (flat_dir / "boot.img").read_bytes() == expected_files["images/boot.img"]
    assert not (flat_dir / "init_boot.img").exists()

    # Corrupting a split chunk must cause SHA-256 verification to fail.
    part1 = assets_dir / "super.img.part01"
    corrupted = bytearray(part1.read_bytes())
    corrupted[0] ^= 0xFF
    part1.write_bytes(bytes(corrupted))

    rc_corrupt = restore_firmware.main(
        [
            "--from-dir",
            str(assets_dir),
            "-o",
            str(tmp_path / "restored_corrupt"),
        ]
    )
    assert rc_corrupt == 1
