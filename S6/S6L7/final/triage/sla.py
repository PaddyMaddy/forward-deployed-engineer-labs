"""SLA due times (SPEC-014), after the review: business days skip weekends, weekend tickets start Monday 09:00."""
from __future__ import annotations

from datetime import datetime, time, timedelta

CLOCK_HOURS = {"P1": 4, "P2": 8}           # REQ-1, REQ-2
BUSINESS_DAYS = {"P3": 3, "P4": 5}         # REQ-3, REQ-4
WEEK_START = time(9, 0)                    # REQ-5


def _aware(dt: datetime, name: str) -> datetime:
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"{name} must be timezone-aware")      # REQ-7
    return dt


def _add_business_days(start: datetime, days: int) -> datetime:
    if start.weekday() >= 5:                                     # REQ-5: Saturday=5, Sunday=6
        start = (start + timedelta(days=7 - start.weekday())).replace(
            hour=WEEK_START.hour, minute=WEEK_START.minute, second=0, microsecond=0)
    d = start
    while days:
        d += timedelta(days=1)
        if d.weekday() < 5:
            days -= 1
    return d


def due_at(priority: str, opened_at: datetime) -> datetime:
    _aware(opened_at, "opened_at")
    if priority in CLOCK_HOURS:
        return opened_at + timedelta(hours=CLOCK_HOURS[priority])
    if priority in BUSINESS_DAYS:
        return _add_business_days(opened_at, BUSINESS_DAYS[priority])
    raise ValueError(f"unknown priority {priority!r}")          # REQ-8


def is_breached(priority: str, opened_at: datetime, now: datetime, resolved_at: datetime | None = None) -> bool:
    _aware(now, "now")
    end = _aware(resolved_at, "resolved_at") if resolved_at else now
    return end > due_at(priority, opened_at)                     # REQ-6
