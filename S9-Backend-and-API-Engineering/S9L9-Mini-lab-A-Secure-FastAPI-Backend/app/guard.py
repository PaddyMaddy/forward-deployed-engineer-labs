"""Input and output guards around the model. They do not make prompt injection impossible; they shrink the risk:
limit and clean what goes in, never let the model's text decide anything by itself, and check what comes out."""
from __future__ import annotations

import re

SUSPICIOUS = re.compile(r"ignore (all |any )?(previous|prior|above) instructions|system prompt|reveal .*(key|secret|password)", re.IGNORECASE)
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
SHAPE = re.compile(r"Category: (network|access|hardware|payroll|general)\. Priority: P[1-4]\.$")


def clean_input(text: str) -> str:
    return CONTROL.sub("", text).strip()


def looks_like_injection(text: str) -> bool:
    return bool(SUSPICIOUS.search(text))


def valid_output(text: str) -> bool:
    return bool(SHAPE.search(text.strip())) and len(text) <= 600
