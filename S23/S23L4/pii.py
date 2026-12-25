"""Redact personal data and secrets from free text before it goes into a training set.

Rules are deliberately simple and testable. Run a dedicated PII detector (for example Microsoft Presidio)
on real data as a second pass; regexes alone miss names and addresses.
"""
from __future__ import annotations

import re

SECRET = re.compile(r"(?i)\b(password|passcode|pin)(\s+is|\s*[:=])\s*\S+")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
EMPLOYEE_ID = re.compile(r"\bPM-EMP-\d{4,6}\b")
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
PHONE = re.compile(r"(?<![\w-])(?:\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\w)")

RULES = [  # order matters: secrets first, phone numbers last (they look like other numbers)
    ("SECRET", SECRET, lambda m: f"{m.group(1)}{m.group(2)} [REDACTED]"),
    ("EMAIL", EMAIL, "[EMAIL]"),
    ("EMPLOYEE_ID", EMPLOYEE_ID, "[EMPLOYEE_ID]"),
    ("IP_ADDRESS", IPV4, "[IP_ADDRESS]"),
    ("PHONE", PHONE, "[PHONE]"),
]


def redact(text: str) -> tuple[str, list[str]]:
    """Return the redacted text and the list of rule names that fired."""
    hits: list[str] = []
    for name, pattern, repl in RULES:
        text, n = pattern.subn(repl, text)
        hits += [name] * n
    return text, hits


def has_pii(text: str) -> bool:
    return any(p.search(text) for name, p, _r in RULES if name != "SECRET") or bool(re.search(r"(?i)password\s+is\s+(?!\[REDACTED\])\S", text))
