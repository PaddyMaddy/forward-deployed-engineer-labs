"""Pure, typed business logic: no I/O here, so it is easy to test."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Literal

log = logging.getLogger(__name__)

Queue = Literal["network", "hardware", "access", "general"]

KEYWORDS: dict[Queue, tuple[str, ...]] = {
    "network": ("vpn", "wifi", "dns", "network", "latency"),
    "hardware": ("laptop", "printer", "battery", "monitor", "keyboard"),
    "access": ("password", "login", "sso", "mfa", "locked"),
}


@dataclass(frozen=True)
class Triage:
    queue: Queue
    priority: int
    reason: str


def triage(title: str, vip: bool = False) -> Triage:
    text = title.lower()
    queue: Queue = "general"
    for q, words in KEYWORDS.items():
        hit = next((w for w in words if w in text), None)
        if hit:
            queue = q
            break
    priority = 2 if any(w in text for w in ("down", "outage", "swelling", "all users")) else 3
    if vip:
        priority -= 1
    result = Triage(queue, max(1, priority), f"matched queue={queue}, vip={vip}")
    log.info("triaged", extra={"title": title, "queue": result.queue, "priority": result.priority})
    return result
