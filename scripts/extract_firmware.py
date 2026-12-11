#!/usr/bin/env python3
"""Extract a Xiaomi fastboot `.tgz` archive, stage flat assets, split >2 GiB files, and emit metadata."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.lib import DEFAULT_CONFIG_PATH  # noqa: E402
from scripts.lib.config import load_config  # noqa: E402
from scripts.lib.log import configure_logging  # noqa: E402
from scripts.lib.parser import parse_fastboot_filename  # noqa: E402

RESERVED_METADATA_FILES = {"layout.json", "file_structure.txt", "SHA256SUMS"}
IO_CHUNK_SIZE = 8 * 1024 * 1024


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(IO_CHUNK_SIZE)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _extract_tar_python(archive: Path, dest_dir: Path) -> None:
    dest_resolved = dest_dir.resolve()
    with tarfile.open(archive, "r:gz") as tf:
        members = tf.getmembers()
        for member in members:
            member_path = Path(member.name)
            if member_path.is_absolute() or ".." in member_path.parts:
                raise ValueError(f"Unsafe tar member path: {member.name}")
            target_path = (dest_dir / member_path).resolve()
            if target_path != dest_resolved and dest_resolved not in target_path.parents:
                raise ValueError(f"Tar member escapes extraction directory: {member.name}")
            if member.issym() or member.islnk():
                link_target = Path(member.linkname)
                resolved_link = (target_path.parent / link_target).resolve()
                if resolved_link != dest_resolved and dest_resolved not in resolved_link.parents:
                    raise ValueError(f"Unsafe tar link target: {member.name} -> {member.linkname}")

        if hasattr(tarfile, "data_filter"):
            tf.extractall(dest_dir, filter="data")
        else:
            tf.extractall(dest_dir)


def _extract_archive(archive: Path, dest_dir: Path) -> None:
    if shutil.which("pigz") and shutil.which("tar"):
        res = subprocess.run(
            ["tar", "-I", "pigz", "-xf", str(archive), "-C", str(dest_dir)],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"tar extraction failed: {res.stderr.strip()}")
        dest_resolved = dest_dir.resolve()
        for root, dirs, files in os.walk(dest_dir, followlinks=False):
            for name in dirs + files:
                candidate = Path(root) / name
                if candidate.is_symlink():
                    resolved = candidate.resolve()
                    if resolved != dest_resolved and dest_resolved not in resolved.parents:
                        raise ValueError(f"Extracted symlink escapes target dir: {candidate}")
    else:
        _extract_tar_python(archive, dest_dir)


def _format_size(size_bytes: int) -> str:
    value = float(size_bytes)
    for unit in ("B", "KiB", "MiB", "GiB"):
        if value < 1024.0 or unit == "GiB":
            return f"{int(value)} B" if unit == "B" else f"{value:.2f} {unit}"
        value /= 1024.0
    return f"{size_bytes} B"


def _build_tree_lines(base_dir: Path) -> list[str]:
    """Generate a deterministic ASCII tree listing of `base_dir`."""
    lines = [f"{base_dir.name}/"]

    def _walk(current: Path, prefix: str) -> None:
        entries = sorted(current.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower(), p.name))
        for idx, entry in enumerate(entries):
            is_last = idx == len(entries) - 1
            connector = "`-- " if is_last else "|-- "
            if entry.is_dir():
                lines.append(f"{prefix}{connector}{entry.name}/")
                extension = "    " if is_last else "|   "
                _walk(entry, prefix + extension)
            else:
                size_str = _format_size(entry.stat().st_size)
                suffix = "*" if os.access(entry, os.X_OK) else ""
                lines.append(f"{prefix}{connector}{entry.name}{suffix} ({size_str})")

    _walk(base_dir, "")
    return lines


def _split_large_file(
    src_path: Path,
    output_dir: Path,
    split_bytes: int,
) -> tuple[str, list[dict[str, Any]]]:
    """Split `src_path` into `.partNN` chunks inside `output_dir`, returning `(full_sha256, parts)`."""
    total_size = src_path.stat().st_size
    num_parts = (total_size + split_bytes - 1) // split_bytes
    width = max(2, len(str(num_parts - 1)))

    full_hasher = hashlib.sha256()
    parts: list[dict[str, Any]] = []

    with src_path.open("rb") as src_fh:
        part_idx = 0
        while True:
            part_name = f"{src_path.name}.part{part_idx:0{width}d}"
            part_path = output_dir / part_name
            part_hasher = hashlib.sha256()
            written = 0

            with part_path.open("wb") as part_fh:
                while written < split_bytes:
                    to_read = min(IO_CHUNK_SIZE, split_bytes - written)
                    chunk = src_fh.read(to_read)
                    if not chunk:
                        break
                    part_fh.write(chunk)
                    full_hasher.update(chunk)
                    part_hasher.update(chunk)
                    written += len(chunk)

            if written == 0:
                part_path.unlink(missing_ok=True)
                break

            parts.append(
                {
                    "asset": part_name,
                    "size_bytes": written,
                    "sha256": part_hasher.hexdigest(),
                }
            )
            part_idx += 1

    return full_hasher.hexdigest(), parts


def stage_firmware_assets(
    archive: Path,
    output_dir: Path,
    *,
    split_bytes: int,
    version: str | None = None,
    delete_archive: bool = False,
) -> dict[str, Any]:
    """Extract `archive`, stage release assets into `output_dir`, and emit metadata files."""
    if not archive.is_file():
        raise FileNotFoundError(f"Archive not found: {archive}")

    output_dir.mkdir(parents=True, exist_ok=True)
    for existing in output_dir.iterdir():
        if existing.is_file() or existing.is_symlink():
            existing.unlink()
        elif existing.is_dir():
            shutil.rmtree(existing)

    with tempfile.TemporaryDirectory(prefix="degas_extract_", dir=output_dir.parent) as tmp:
        stage_dir = Path(tmp) / "extracted"
        stage_dir.mkdir(parents=True, exist_ok=True)
        _extract_archive(archive, stage_dir)

        if delete_archive:
            archive.unlink(missing_ok=True)

        top_entries = list(stage_dir.iterdir())
        if len(top_entries) == 1 and top_entries[0].is_dir():
            content_root = top_entries[0]
            root_dir = content_root.name
        else:
            content_root = stage_dir
            root_dir = ""

        tree_lines = _build_tree_lines(content_root)

        rel_files = sorted(
            [p for p in content_root.rglob("*") if p.is_file()],
            key=lambda p: p.relative_to(content_root).as_posix(),
        )
        if not rel_files:
            raise ValueError(f"Archive {archive.name} contains no regular files")

        seen_basenames: dict[str, str] = {}
        for fpath in rel_files:
            rel_posix = fpath.relative_to(content_root).as_posix()
            base = fpath.name
            if base in RESERVED_METADATA_FILES:
                raise ValueError(f"Archive contains file colliding with reserved metadata name: {rel_posix}")
            if base in seen_basenames:
                raise ValueError(
                    f"Duplicate basename '{base}' in archive: '{seen_basenames[base]}' vs '{rel_posix}'"
                )
            seen_basenames[base] = rel_posix

        file_records: list[dict[str, Any]] = []
        asset_hashes: dict[str, str] = {}
        total_uncompressed = 0

        for fpath in rel_files:
            rel_posix = fpath.relative_to(content_root).as_posix()
            size_bytes = fpath.stat().st_size
            executable = os.access(fpath, os.X_OK)
            total_uncompressed += size_bytes

            if size_bytes == 0:
                fpath.unlink()
                file_records.append(
                    {
                        "path": rel_posix,
                        "size_bytes": 0,
                        "sha256": hashlib.sha256(b"").hexdigest(),
                        "executable": executable,
                        "split": False,
                        "empty": True,
                        "asset": None,
                    }
                )
            elif size_bytes > split_bytes:
                full_sha256, parts = _split_large_file(fpath, output_dir, split_bytes)
                fpath.unlink()
                for part in parts:
                    asset_hashes[part["asset"]] = part["sha256"]
                file_records.append(
                    {
                        "path": rel_posix,
                        "size_bytes": size_bytes,
                        "sha256": full_sha256,
                        "executable": executable,
                        "split": True,
                        "parts": parts,
                    }
                )
            else:
                dest_asset = output_dir / fpath.name
                shutil.move(str(fpath), str(dest_asset))
                digest = _sha256_file(dest_asset)
                asset_hashes[dest_asset.name] = digest
                file_records.append(
                    {
                        "path": rel_posix,
                        "size_bytes": size_bytes,
                        "sha256": digest,
                        "executable": executable,
                        "split": False,
                        "asset": dest_asset.name,
                    }
                )

        tree_path = output_dir / "file_structure.txt"
        tree_path.write_text("\n".join(tree_lines) + "\n", encoding="utf-8")
        asset_hashes[tree_path.name] = _sha256_file(tree_path)

        layout = {
            "schema_version": 1,
            "version": version,
            "archive_filename": archive.name,
            "root_dir": root_dir,
            "split_threshold_bytes": split_bytes,
            "total_uncompressed_bytes": total_uncompressed,
            "file_count": len(file_records),
            "files": file_records,
        }
        layout_path = output_dir / "layout.json"
        layout_path.write_text(json.dumps(layout, indent=2) + "\n", encoding="utf-8")
        asset_hashes[layout_path.name] = _sha256_file(layout_path)

        sums_lines = [f"{asset_hashes[name]}  {name}\n" for name in sorted(asset_hashes)]
        sums_path = output_dir / "SHA256SUMS"
        sums_path.write_text("".join(sums_lines), encoding="utf-8")

        return {
            "version": version,
            "root_dir": root_dir,
            "total_uncompressed_bytes": total_uncompressed,
            "original_file_count": len(file_records),
            "asset_count": len(asset_hashes) + 1,
            "output_dir": str(output_dir),
        }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract a fastboot .tgz into flat release assets with layout.json and SHA256SUMS."
    )
    parser.add_argument("archive", type=Path, help="Path to the fastboot .tgz archive.")
    parser.add_argument("-o", "--output-dir", type=Path, required=True, help="Asset staging directory.")
    parser.add_argument("--split-bytes", type=int, help="Split files larger than this byte threshold.")
    parser.add_argument("--version", help="Explicit firmware version string (auto-detected if omitted).")
    parser.add_argument(
        "--delete-archive",
        action="store_true",
        help="Delete the .tgz archive immediately after extraction to reduce peak disk usage.",
    )
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--json", action="store_true", dest="json_output")
    parser.add_argument("-v", "--verbose", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logger = configure_logging(args.verbose, name="extract_firmware")
    config = load_config(args.config)

    split_bytes = args.split_bytes or config.split_threshold_bytes
    version = args.version
    if not version:
        try:
            version = parse_fastboot_filename(args.archive.name, config).version
        except ValueError:
            version = None

    try:
        summary = stage_firmware_assets(
            args.archive,
            args.output_dir,
            split_bytes=split_bytes,
            version=version,
            delete_archive=args.delete_archive,
        )
    except Exception as exc:
        logger.error("Extraction failed: %s", exc)
        return 1

    logger.info(
        "Staged %d asset(s) from %d archive file(s) (%s) into %s",
        summary["asset_count"],
        summary["original_file_count"],
        _format_size(summary["total_uncompressed_bytes"]),
        args.output_dir,
    )
    if args.json_output:
        print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
