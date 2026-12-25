"""Redact PII and secrets before anything is stored or logged, and pseudonymize user ids with a keyed hash.

The patterns cover structured identifiers; for names and addresses add an NER detector such as Presidio.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re

PATTERNS = [
    ("SECRET", re.compile(r"\b(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,})\b")),
    ("PASSWORD", re.compile(r"(?i)\b(password|passcode|pin)(\s+is|\s*[:=])\s*\S+")),
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("CARD", re.compile(r"\b\d(?:[ -]?\d){12,15}\b")),
    ("PHONE", re.compile(r"(?<![\w-])\+?\d{1,3}[\s.-]?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\w)")),
    ("IP", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
]


def redact(text: str) -> tuple[str, list[str]]:
    found = []
    for name, pat in PATTERNS:
        if name == "PASSWORD":
            text, n = pat.subn(lambda m: f"{m.group(1)}{m.group(2)} [PASSWORD]", text)
        else:
            text, n = pat.subn(f"[{name}]", text)
        found += [name] * n
    return text, found


def pseudonymize(user_id: str, key: bytes | None = None) -> str:
    """Same user -> same token (so analytics and deletion still work), but the id cannot be read back without the key."""
    key = key or os.environ.get("PSEUDO_KEY", "lab-only-key-change-me").encode()
    return "u_" + hmac.new(key, user_id.lower().encode(), hashlib.sha256).hexdigest()[:16]
