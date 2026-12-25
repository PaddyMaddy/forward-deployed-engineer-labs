"""Tests written from SPEC-014 before the code. Each test names the requirement it proves (spec_trace.py checks this)."""
from datetime import datetime, timedelta, timezone

import pytest

from triage.sla import due_at, is_breached

CT = timezone(timedelta(hours=-6))        # US Central (CST) all week: no DST change Nov 26 - Dec 4
THU_10 = datetime(2026, 11, 26, 10, 0, tzinfo=CT)     # a Thursday
FRI_10 = datetime(2026, 11, 27, 10, 0, tzinfo=CT)     # a Friday
SAT_11 = datetime(2026, 11, 28, 11, 0, tzinfo=CT)


@pytest.mark.req("REQ-1")
def test_p1_four_clock_hours_even_overnight():
    assert due_at("P1", FRI_10.replace(hour=22)) == datetime(2026, 11, 28, 2, 0, tzinfo=CT)


@pytest.mark.req("REQ-2")
def test_p2_eight_clock_hours():
    assert due_at("P2", FRI_10) == FRI_10 + timedelta(hours=8)


@pytest.mark.req("REQ-3")
def test_p3_skips_the_weekend():
    assert due_at("P3", THU_10) == datetime(2026, 12, 1, 10, 0, tzinfo=CT)      # Tuesday, after the weekend


@pytest.mark.req("REQ-4")
def test_p4_five_business_days():
    assert due_at("P4", FRI_10) == datetime(2026, 12, 4, 10, 0, tzinfo=CT)      # next Friday


@pytest.mark.req("REQ-5")
def test_weekend_ticket_starts_monday_0900():
    assert due_at("P3", SAT_11) == datetime(2026, 12, 3, 9, 0, tzinfo=CT)       # Mon 09:00 + 3 business days


@pytest.mark.req("REQ-6")
@pytest.mark.parametrize("now,resolved,expected", [
    (FRI_10 + timedelta(hours=3), None, False),
    (FRI_10 + timedelta(hours=5), None, True),
    (FRI_10 + timedelta(days=2), FRI_10 + timedelta(hours=3, minutes=59), False),
    (FRI_10 + timedelta(days=2), FRI_10 + timedelta(hours=4, minutes=1), True),
])
def test_breach_flag(now, resolved, expected):
    assert is_breached("P1", FRI_10, now, resolved) is expected


@pytest.mark.req("REQ-7")
def test_naive_datetimes_are_rejected():
    with pytest.raises(ValueError):
        due_at("P1", datetime(2026, 11, 27, 10, 0))


@pytest.mark.req("REQ-8")
def test_unknown_priority():
    with pytest.raises(ValueError):
        due_at("P9", FRI_10)
