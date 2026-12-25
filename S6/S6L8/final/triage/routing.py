"""Route a triaged ticket to an assignment group (SPEC-015)."""
from __future__ import annotations

from dataclasses import dataclass

from triage.rules import triage

GROUPS = {                                   # REQ-1
    "network": "Network Operations",
    "access": "Identity and Access",
    "hardware": "End-User Computing",
    "payroll": "HR Systems",
}
CONFIDENTIAL_WORDS = ("salary", "payslip")   # REQ-3


@dataclass(frozen=True)
class Route:                                 # REQ-4
    group: str
    notify: tuple[str, ...]
    confidential: bool


def route(text: str, affected_users: int = 1) -> Route:
    t = triage(text, affected_users)
    notify = ("Major Incident Manager",) if t.priority == "P1" else ()          # REQ-2
    confidential = t.category == "payroll" and any(w in text.lower() for w in CONFIDENTIAL_WORDS)
    return Route(GROUPS.get(t.category, "Service Desk"), notify, confidential)
