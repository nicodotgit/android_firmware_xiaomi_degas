"""Shared standard-library helpers for the Xiaomi 14T (degas) firmware dumper."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = REPO_ROOT / "config" / "device.json"
DEFAULT_MANIFESTS_DIR = REPO_ROOT / "manifests"
