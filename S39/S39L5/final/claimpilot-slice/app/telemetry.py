"""Structured JSON logs with a claim correlation id, personal data redacted, and simple counters for the dashboard."""
from __future__ import annotations

import json
import re
import time
from collections import Counter

REDACT = [(re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[ssn]"),                     # social security numbers
          (re.compile(r"\b\d{2}-\d{7}\b"), "[tax-id]"),                          # employer identification numbers
          (re.compile(r"\(\d{3}\) ?\d{3}-\d{4}|\b\d{3}[.-]\d{3}-\d{4}\b"), "[phone]"),  # US phone numbers
          (re.compile(r"\b\d{9,18}\b"), "[number]"),                             # NPIs, member and account numbers
          (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[email]"),
          (re.compile(r"\b(?:[A-Z][a-z]+ ){1,2}[A-Z][a-z]+ \(sample\)"), "[name]")]


def redact(text: str) -> str:
    for pattern, repl in REDACT:
        text = pattern.sub(repl, text)
    return text


class Telemetry:
    def __init__(self, sink=None):
        self.lines: list[str] = []
        self.sink = sink
        self.counters: Counter = Counter()
        self.durations: list[float] = []

    def event(self, name: str, claim_id: str | None = None, **fields) -> None:
        rec = {"ts": round(time.time(), 3), "event": name, "claim_id": claim_id}
        rec.update({k: (redact(v) if isinstance(v, str) else v) for k, v in fields.items()})
        line = json.dumps(rec, sort_keys=True)
        self.lines.append(line)
        if self.sink:
            self.sink(line)
        self.counters[name] += 1
        if name == "claim.routed":
            self.counters["route." + fields.get("route", "?")] += 1
        if "duration_ms" in fields:
            self.durations.append(fields["duration_ms"])

    def snapshot(self) -> dict:
        routed = sum(v for k, v in self.counters.items() if k.startswith("route."))
        d = sorted(self.durations)
        return {"claims_routed": routed,
                "straight_through_rate": round(self.counters["route.straight_through"] / routed, 3) if routed else 0.0,
                "review_rate": round(self.counters["route.review"] / routed, 3) if routed else 0.0,
                "deficiency_rate": round(self.counters["route.deficiency"] / routed, 3) if routed else 0.0,
                "registration_failures": self.counters["coreclaims.failed"],
                "p95_ms": d[max(0, int(0.95 * len(d)) - 1)] if d else None}
