"""Triage logic shared by both operator tools. Rule-based on purpose: fast, explainable, no API key.
Swap classify() for an LLM call later; the tools do not change."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

RULES = {
    "Network": ["vpn", "wi-fi", "wifi", "network", "internet", "dns", "proxy"],
    "Access": ["password", "mfa", "login", "sign in", "access", "permission", "locked"],
    "Hardware": ["laptop", "battery", "printer", "scanner", "monitor", "keyboard"],
    "Software": ["export", "crm", "error", "crash", "install", "sync", "job"],
}
URGENT = ["swelling", "smoke", "fire", "outage", "everyone", "all users", "production down", "payroll"]
REPLIES = {
    "Network": "Please remove and re-add the VPN profile, then sign in again with single sign-on. If it still drops, tell us the times it happened.",
    "Access": "We have sent a fresh reset link to your manager's approved channel. Use it within 15 minutes.",
    "Hardware": "Please stop using the device and keep it unplugged. We will collect it and bring a replacement today.",
    "Software": "We are checking the job logs and will rerun it for the failed day only. No action is needed from you.",
    "Inquiry": "Thanks for reaching out. A service desk analyst will reply within one business day.",
}


@dataclass
class Triage:
    queue: str
    priority: int
    confidence: float
    reasons: list[str] = field(default_factory=list)


def classify(text: str) -> Triage:
    t = text.lower()
    hits = {q: [w for w in words if w in t] for q, words in RULES.items()}
    queue, matched = max(hits.items(), key=lambda kv: len(kv[1]))
    if not matched:
        queue = "Inquiry"
    urgent = [w for w in URGENT if w in t]
    priority = 1 if urgent else 2 if len(matched) >= 2 else 3 if matched else 4
    reasons = [f"matched {queue} keywords: {', '.join(matched)}"] if matched else ["no queue keywords: sent to Inquiry"]
    if urgent:
        reasons.append(f"urgent words: {', '.join(urgent)}")
    confidence = round(min(0.95, 0.4 + 0.2 * len(matched) + 0.15 * len(urgent)), 2)
    return Triage(queue, priority, confidence, reasons)


def draft_reply(text: str, caller: str = "there") -> str:
    tri = classify(text)
    return f"Hi {caller},\n\n{REPLIES[tri.queue]}\n\nPaddyMaddy Service Desk"


def load_tickets(path: str | Path = Path(__file__).parent / "data" / "tickets.csv", now: datetime | None = None) -> "pd.DataFrame":
    import pandas as pd          # imported here so the triage rules work without pandas

    df = pd.read_csv(path, dtype={"assignee": "string"}).fillna({"assignee": ""})
    now = now or datetime(2026, 11, 30, 10, 0, tzinfo=timezone.utc)     # fixed "now" so the sample data looks the same every day
    df["age_hours"] = ((now - pd.to_datetime(df["opened_at"], utc=True)).dt.total_seconds() / 3600).round(1)
    return df
