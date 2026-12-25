"""Key safety: keys come from the environment (or a secret store), are never printed, and never reach the logs."""
from __future__ import annotations

import logging
import os
import re
from pathlib import Path

KEY_SHAPES = re.compile(r"(sk-(?:proj-|ant-)?[A-Za-z0-9_\-]{16,}|AIza[0-9A-Za-z_\-]{30,}|gsk_[A-Za-z0-9]{20,})")


def get_key(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is not set. Put it in .env (git-ignored) or your secret store; never in code.")
    return value


def mask(value: str) -> str:
    return value[:4] + "..." + value[-2:] if len(value) > 10 else "***"


class RedactKeys(logging.Filter):
    """Attach to every handler: anything key-shaped in a log line is replaced before it is written."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = KEY_SHAPES.sub("[REDACTED]", record.getMessage())
        record.args = ()
        return True


def env_is_ignored(repo: Path = Path(".")) -> bool:
    gi = repo / ".gitignore"
    return gi.exists() and any(line.strip() in (".env", "*.env", ".env*") for line in gi.read_text().splitlines())
