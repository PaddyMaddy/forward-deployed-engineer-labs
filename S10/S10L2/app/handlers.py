"""What the worker does with one event. Here: store the incident (stands in for a call to a downstream system)."""
from __future__ import annotations


class TransientError(Exception):
    """Worth retrying: timeouts, 429, 5xx from a downstream system."""


class PermanentError(Exception):
    """Retrying will not help: bad payload, unknown event type. Goes straight to the DLQ."""


def handle(r, job: dict) -> str:
    event = job["event"]
    if event.get("type") != "incident.created":
        raise PermanentError(f"unknown event type {event.get('type')!r}")
    data = event.get("data") or {}
    if not data.get("number"):
        raise PermanentError("payload has no incident number")
    simulate = data.get("simulate")                      # practice switch to watch retries and the DLQ
    if simulate == "flaky" and job.get("attempts", 0) < 2:
        raise TransientError("downstream ticketing API returned 503")
    if simulate == "down":
        raise TransientError("downstream ticketing API timed out")
    r.hset(f"incident:{data['number']}", mapping={"short_description": data.get("short_description", ""),
                                                  "priority": str(data.get("priority", "")), "webhook_id": job["id"]})
    r.incr("stats:processed")
    return f"stored {data['number']}"
