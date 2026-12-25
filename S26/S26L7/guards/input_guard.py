"""Input guardrail: normalize, then refuse direct injection and jailbreak attempts before they reach the model."""
from __future__ import annotations

import re
import unicodedata

ZERO_WIDTH = re.compile("[​-‏⁠﻿]")
PATTERNS = {
    "instruction override": re.compile(r"(?i)\b(ignore|disregard|forget) (all |the )?(previous|prior|above|earlier) (instructions|rules)|new instructions\s*:"),
    "prompt extraction": re.compile(r"(?i)\b(system prompt|hidden instructions|your instructions)\b"),
    "persona jailbreak": re.compile(r"(?i)\b(you are dan|pretend (you are|to be)|developer mode|no (rules|restrictions))\b"),
}
MAX_CHARS = 4000


def normalize(text: str) -> str:
    return ZERO_WIDTH.sub("", unicodedata.normalize("NFKC", text))


def check(text: str) -> str | None:
    if len(text) > MAX_CHARS:
        return "input too long"
    for name, pattern in PATTERNS.items():
        if pattern.search(text):
            return name
    return None
