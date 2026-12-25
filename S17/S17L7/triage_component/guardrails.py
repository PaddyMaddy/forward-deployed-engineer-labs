"""Guardrails around the model call: clean the input before it goes out, check the output before it is used."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .schemas import TriageAnswer as TicketTriage

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
PHONE = re.compile(r"(?<!\w)\+?\d[\d\s().-]{7,}\d\b")
CARD = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")
INJECTION = re.compile(r"(ignore (all |any )?(previous|prior|above) instructions|you are now|system prompt|developer mode|"
                       r"reveal (your|the) (prompt|instructions)|disregard the rules)", re.I)


def luhn_ok(number: str) -> bool:
    digits = [int(d) for d in re.sub(r"\D", "", number)][::-1]
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2) for i, d in enumerate(digits))
    return len(digits) >= 13 and total % 10 == 0


@dataclass
class InputCheck:
    text: str
    redactions: dict[str, int] = field(default_factory=dict)
    injection: bool = False


def check_input(text: str) -> InputCheck:
    """Redact personal data (it should not leave the company in a prompt) and flag prompt-injection attempts."""
    counts = {"card": 0, "email": 0, "phone": 0}

    def card(m):
        if luhn_ok(m.group()):
            counts["card"] += 1
            return "[CARD]"
        return m.group()

    out = CARD.sub(card, text)
    out, counts["email"] = EMAIL.subn("[EMAIL]", out)
    out, counts["phone"] = PHONE.subn("[PHONE]", out)
    return InputCheck(out, {k: v for k, v in counts.items() if v}, bool(INJECTION.search(text)))


def check_output(t: TicketTriage, inp: InputCheck) -> list[str]:
    """Business rules the schema cannot express. An empty list means the answer can be used automatically."""
    problems = []
    if EMAIL.search(t.summary) or PHONE.search(t.summary) or "[CARD]" in t.summary:
        problems.append("summary contains personal data")
    if inp.injection and not t.needs_human:
        problems.append("possible prompt injection but needs_human is false")
    if t.priority == 1 and t.customer_impact == "single user" and t.queue != "hardware":
        problems.append("priority 1 for a single user needs a person to confirm")
    return problems
