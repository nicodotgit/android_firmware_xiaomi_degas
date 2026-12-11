"""Structured plain-text logging and GitHub Actions output helpers."""

from __future__ import annotations

import logging
import os
import sys
import uuid
from pathlib import Path


class _BracketFormatter(logging.Formatter):
    """Formats log records as `[LEVEL] message` without timestamps or emojis."""

    LEVEL_MAP = {
        logging.DEBUG: "DEBUG",
        logging.INFO: "INFO",
        logging.WARNING: "WARN",
        logging.ERROR: "ERROR",
        logging.CRITICAL: "ERROR",
    }

    def format(self, record: logging.LogRecord) -> str:
        level = self.LEVEL_MAP.get(record.levelno, record.levelname)
        return f"[{level}] {record.getMessage()}"


def configure_logging(verbose: bool = False, name: str = "fwdump") -> logging.Logger:
    """Configure and return a stderr logger using plain `[LEVEL] message` output."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG if verbose else logging.INFO)
    logger.handlers.clear()
    logger.propagate = False

    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(_BracketFormatter())
    logger.addHandler(handler)
    return logger


def write_github_output(values: dict[str, str], output_path: str | Path | None = None) -> None:
    """Append key-value pairs to `$GITHUB_OUTPUT` when running in GitHub Actions."""
    target = output_path or os.environ.get("GITHUB_OUTPUT")
    if not target:
        return

    path = Path(target)
    with path.open("a", encoding="utf-8") as fh:
        for key, raw_value in values.items():
            value = str(raw_value)
            if "\n" in value:
                delimiter = f"EOF_{uuid.uuid4().hex}"
                fh.write(f"{key}<<{delimiter}\n{value}\n{delimiter}\n")
            else:
                fh.write(f"{key}={value}\n")
