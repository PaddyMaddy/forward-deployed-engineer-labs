"""Intent detection for workflow triggers. Rule-based here; in production an LLM with structured output fills the
same Intent (the API does not change)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

ORDER = re.compile(r"\bPM-ORD-\d{4}\b", re.I)


@dataclass
class Intent:
    name: str                       # question | refund | cancel_subscription | change_address | human
    slots: dict = field(default_factory=dict)


def detect(text: str) -> Intent:
    t = text.lower()
    order = ORDER.search(text)
    slots = {"order_id": order.group(0).upper()} if order else {}
    if re.search(r"\b(human|agent|person|representative)\b", t):
        return Intent("human", slots)
    if order and re.search(r"\b(refund|money back|return)\b", t):
        return Intent("refund", slots)
    if re.search(r"\bcancel\b.*\b(plus|subscription|membership)\b", t):
        return Intent("cancel_subscription", slots)
    if order and "address" in t:
        return Intent("change_address", slots)
    return Intent("question", slots)
