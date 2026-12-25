"""SLA due times (SPEC-014). First version written by the coding agent."""
from __future__ import annotations

from datetime import datetime, timedelta

CLOCK_HOURS = {"P1": 4, "P2": 8}
BUSINESS_DAYS = {"P3": 3, "P4": 5}


def due_at(priority: str, opened_at: datetime) -> datetime:
    if priority in CLOCK_HOURS:
        return opened_at + timedelta(hours=CLOCK_HOURS[priority])
    if priority in BUSINESS_DAYS:
        return opened_at + timedelta(days=BUSINESS_DAYS[priority])
    raise ValueError(f"unknown priority {priority}")


def is_breached(priority: str, opened_at: datetime, now: datetime, resolved_at: datetime | None = None) -> bool:
    return (resolved_at or now) > due_at(priority, opened_at)
