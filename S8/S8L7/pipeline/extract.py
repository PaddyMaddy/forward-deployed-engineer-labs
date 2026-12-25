"""Read bytes and find the encoding instead of guessing: BOM -> UTF-8 -> Windows-1252 (what Excel on Windows writes)."""
from __future__ import annotations

from pathlib import Path


def read_text(path: Path) -> tuple[str, str]:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8"), "utf-8-sig"
    try:
        return raw.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252"), "cp1252"
