"""End-to-end tests for upload streaming, 0-byte safety, and finalize sync -> README update."""

from __future__ import annotations

import hashlib
import http.server
import json
import os
import tarfile
import threading
from pathlib import Path

from scripts import apply_results, extract_firmware, restore_firmware, update_index, validate_manifests
from scripts.lib.config import load_config
from scripts.lib.github_api import GitHubClient
from scripts.lib.manifest import build_entry_from_parsed, empty_manifest, load_manifest, save_manifest
from scripts.lib.parser import parse_fastboot_filename


def test_github_client_upload_asset_streams_exact_bytes(tmp_path: Path) -> None:
    received: dict[str, object] = {}

    class _Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self) -> None:  # noqa: N802
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length)
            received["path"] = self.path
            received["content_length"] = length
            received["body"] = body
            resp = json.dumps({"id": 42, "name": "payload.bin", "size": len(body)}).encode("utf-8")
            self.send_response(201)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

        def log_message(self, format: str, *args: object) -> None:
            return

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        payload = os.urandom(5 * 1024 * 1024 + 123)  # > 4 MiB chunk boundary
        asset_path = tmp_path / "payload.bin"
        asset_path.write_bytes(payload)

        client = GitHubClient("degas-developers/android_firmware_xiaomi_degas", token="test-token")
        release = {
            "id": 99,
            "upload_url": f"http://127.0.0.1:{port}/uploads/99/assets{{?name,label}}",
        }
        uploaded = client.upload_asset(release, asset_path)
        assert uploaded["size"] == len(payload)
        assert received["content_length"] == len(payload)
        assert received["body"] == payload
        assert "name=payload.bin" in str(received["path"])
    finally:
        server.shutdown()
        server.server_close()


def test_extract_and_restore_preserves_empty_files(tmp_path: Path) -> None:
    root_name = "degas_eea_global_images_OS3.0.306.0.WNEEUXM_16.0"
    src_root = tmp_path / "src" / root_name
    (src_root / "images").mkdir(parents=True)
    (src_root / "images" / "boot.img").write_bytes(b"BOOT" * 1024)
    (src_root / "images" / "empty_marker.txt").write_bytes(b"")

    tgz_path = (
        tmp_path
        / "degas_eea_global_images_OS3.0.306.0.WNEEUXM_20260916.0000.00_16.0_eea_be2619498d.tgz"
    )
    with tarfile.open(tgz_path, "w:gz") as tf:
        tf.add(src_root, arcname=root_name)

    assets_dir = tmp_path / "assets"
    assert extract_firmware.main([str(tgz_path), "-o", str(assets_dir)]) == 0
    assert not (assets_dir / "empty_marker.txt").exists()

    layout = json.loads((assets_dir / "layout.json").read_text(encoding="utf-8"))
    empty_entry = next(f for f in layout["files"] if f["path"] == "images/empty_marker.txt")
    assert empty_entry["empty"] is True
    assert empty_entry["asset"] is None

    restored_dir = tmp_path / "restored"
    assert restore_firmware.main(["--from-dir", str(assets_dir), "-o", str(restored_dir)]) == 0
    restored_empty = restored_dir / root_name / "images" / "empty_marker.txt"
    assert restored_empty.is_file()
    assert restored_empty.read_bytes() == b""


def test_finalize_sync_merges_manifests_and_updates_readme(tmp_path: Path, monkeypatch) -> None:
    config = load_config()
    manifests_dir = tmp_path / "manifests"
    prepared_dir = tmp_path / "prepared_manifests"
    results_dir = tmp_path / "results"
    results_dir.mkdir()

    for d in (manifests_dir, prepared_dir):
        d.mkdir()
        for region in config.regions:
            save_manifest(empty_manifest(region), d)

    older_fn = "degas_eea_global_images_OS3.0.4.0.WNEEUXM_20251126.0000.00_16.0_eea_ea39769fd6.tgz"
    newer_fn = "degas_eea_global_images_OS3.0.306.0.WNEEUXM_20260916.0000.00_16.0_eea_be2619498d.tgz"

    # Main branch only knew older build; prepared_manifests discovered newer build during check.
    eea_main = empty_manifest("eea")
    eea_main["builds"].append(build_entry_from_parsed(parse_fastboot_filename(older_fn, config)))
    save_manifest(eea_main, manifests_dir)

    eea_prep = empty_manifest("eea")
    eea_prep["builds"].extend(
        [
            build_entry_from_parsed(parse_fastboot_filename(older_fn, config)),
            build_entry_from_parsed(parse_fastboot_filename(newer_fn, config)),
        ]
    )
    save_manifest(eea_prep, prepared_dir)

    # Result artifact for newer build; older build already published on GitHub previously.
    newer_md5 = "be2619498d" + "a" * 22
    newer_sha = hashlib.sha256(b"newer").hexdigest()
    (results_dir / "result-OS3.0.306.0.WNEEUXM.json").write_text(
        json.dumps(
            {
                "region": "eea",
                "version": "OS3.0.306.0.WNEEUXM",
                "release_tag": "OS3.0.306.0.WNEEUXM",
                "released_at": "2026-10-14T03:06:41Z",
                "md5": newer_md5,
                "sha256": newer_sha,
                "size_bytes": 8_380_000_000,
                "asset_count": 65,
            }
        ),
        encoding="utf-8",
    )

    older_md5 = "ea39769fd6" + "b" * 22
    older_sha = hashlib.sha256(b"older").hexdigest()

    class _FakeGH:
        def __init__(self, repo: str) -> None:
            self.repo = repo

        def list_releases(self) -> list[dict[str, object]]:
            return [
                {
                    "tag_name": "OS3.0.4.0.WNEEUXM",
                    "draft": False,
                    "published_at": "2025-12-01T00:00:00Z",
                    "body": (
                        f"| Archive MD5 | `{older_md5}` |\n"
                        f"| Archive SHA-256 | `{older_sha}` |\n"
                    ),
                }
            ]

    monkeypatch.setattr(apply_results, "GitHubClient", _FakeGH)

    rc_apply = apply_results.main(
        [
            "--merge-manifests",
            str(prepared_dir),
            "--sync-github",
            "--manifests-dir",
            str(manifests_dir),
            str(results_dir / "result-OS3.0.306.0.WNEEUXM.json"),
        ]
    )
    assert rc_apply == 0
    assert validate_manifests.main(["--manifests-dir", str(manifests_dir)]) == 0

    eea_final = load_manifest("eea", manifests_dir)["builds"]
    assert [b["version"] for b in eea_final] == ["OS3.0.306.0.WNEEUXM", "OS3.0.4.0.WNEEUXM"]
    assert all(b["status"] == "released" for b in eea_final)
    assert eea_final[1]["md5"] == older_md5

    readme = tmp_path / "README.md"
    readme.write_text(
        "# Test\n"
        f"{update_index.LATEST_START}\nold\n{update_index.LATEST_END}\n\n"
        f"{update_index.ARCHIVE_START}\nold\n{update_index.ARCHIVE_END}\n",
        encoding="utf-8",
    )
    index_json = tmp_path / "index.json"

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

    text = readme.read_text(encoding="utf-8")
    assert text.index("OS3.0.306.0.WNEEUXM") < text.index("OS3.0.4.0.WNEEUXM")
    assert "releases/tag/OS3.0.306.0.WNEEUXM" in text
    assert "releases/download/OS3.0.306.0.WNEEUXM/boot.img" in text
    assert "releases/download/OS3.0.4.0.WNEEUXM/boot.img" in text
    assert "Queued" not in text.split("Europe (EEA)")[2].split("</details>")[0]
