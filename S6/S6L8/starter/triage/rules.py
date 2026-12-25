"""Ticket triage rules for the PaddyMaddy service desk (version 2: category + priority)."""
from __future__ import annotations

from dataclasses import dataclass

CATEGORIES: dict[str, tuple[str, ...]] = {
    "network": ("vpn", "wifi", "wi-fi", "dns", "network", "latency"),
    "access": ("password", "login", "locked out", "mfa", "sso", "permission"),
    "hardware": ("laptop", "battery", "monitor", "keyboard", "printer"),
    "payroll": ("payroll", "salary", "payslip"),
}
SAFETY = ("smoke", "swelling", "burning smell", "sparks")
URGENT = ("down", "outage", "cannot work", "data loss", "security incident")
WIDE_IMPACT = 50          # users affected at which a ticket counts as wide impact


@dataclass(frozen=True)
class Triage:
    category: str
    priority: str          # P1 (highest) .. P4


def categorize(text: str) -> str:
    """Return the first category whose keywords appear in the ticket text, else 'general'."""
    t = text.lower()
    for category, words in CATEGORIES.items():
        if any(w in t for w in words):
            return category
    return "general"


def prioritize(text: str, affected_users: int = 1) -> str:
    """P1: safety risk, or urgent and wide impact. P2: urgent or wide impact. P3: access or payroll. P4: the rest."""
    if affected_users < 1:
        raise ValueError("affected_users must be at least 1")
    t = text.lower()
    urgent = any(w in t for w in URGENT)
    wide = affected_users >= WIDE_IMPACT
    if any(w in t for w in SAFETY) or (urgent and wide):
        return "P1"
    if urgent or wide:
        return "P2"
    if categorize(text) in ("access", "payroll"):
        return "P3"
    return "P4"


def triage(text: str, affected_users: int = 1) -> Triage:
    return Triage(categorize(text), prioritize(text, affected_users))
