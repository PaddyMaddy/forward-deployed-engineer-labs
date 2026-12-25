"""Triage logic shared by the Gradio app (Hugging Face Space) and the FastAPI service (Render, Railway, Replit)."""
from __future__ import annotations

from dataclasses import dataclass, field

RULES = {
    "Network": ["vpn", "wi-fi", "wifi", "network", "internet", "dns"],
    "Access": ["password", "mfa", "login", "sign in", "access", "locked"],
    "Hardware": ["laptop", "battery", "printer", "scanner", "monitor"],
    "Software": ["export", "crm", "error", "crash", "install", "sync"],
}
URGENT = ["swelling", "smoke", "fire", "outage", "everyone", "payroll"]


@dataclass
class Triage:
    queue: str
    priority: int
    reasons: list[str] = field(default_factory=list)


def classify(text: str) -> Triage:
    t = text.lower()
    hits = {q: [w for w in words if w in t] for q, words in RULES.items()}
    queue, matched = max(hits.items(), key=lambda kv: len(kv[1]))
    urgent = [w for w in URGENT if w in t]
    if not matched:
        queue = "Inquiry"
    priority = 1 if urgent else 2 if len(matched) >= 2 else 3 if matched else 4
    reasons = ([f"{queue} keywords: {', '.join(matched)}"] if matched else ["no queue keywords"]) + ([f"urgent: {', '.join(urgent)}"] if urgent else [])
    return Triage(queue, priority, reasons)
