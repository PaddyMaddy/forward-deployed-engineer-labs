"""Ticket triage rules for the PaddyMaddy service desk (version 1: category only)."""
from __future__ import annotations

CATEGORIES: dict[str, tuple[str, ...]] = {
    "network": ("vpn", "wifi", "wi-fi", "dns", "network", "latency"),
    "access": ("password", "login", "locked out", "mfa", "sso", "permission"),
    "hardware": ("laptop", "battery", "monitor", "keyboard", "printer"),
    "payroll": ("payroll", "salary", "payslip"),
}


def categorize(text: str) -> str:
    """Return the first category whose keywords appear in the ticket text, else 'general'."""
    t = text.lower()
    for category, words in CATEGORIES.items():
        if any(w in t for w in words):
            return category
    return "general"
