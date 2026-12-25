import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.router import Breaker  # noqa: E402
from simulate_day import run  # noqa: E402


def test_breaker_cycle():
    b = Breaker(threshold=2, cooldown_s=30)
    assert b.allow(0) and not b.failure(0) and b.failure(1)     # opens on the 2nd failure
    assert not b.allow(10) and b.allow(31)                       # half-open after the cooldown
    b.success()
    assert b.allow(32) and b.failures == 0


def test_outage_routes_to_fallback_then_recovers():
    res = run(30, (8, 17))
    routes = [r["route"] for r in res["rows"]]
    assert routes[:7] == ["primary"] * 7 and routes[7] == "fallback"
    assert res["events"] == ["breaker OPEN for primary after 500", "breaker CLOSED for primary", "breaker OPEN for small after 500"]
    assert res["primary_calls"] < 30                              # the open breaker skipped the failing provider


def test_budget_degrades_to_small_then_cache():
    res = run(30, (8, 17))
    routes = [r["route"] for r in res["rows"]]
    assert "small" in routes and routes[-1] in ("small", "cache", "safe_message")
    assert res["spent"] <= res["budget"] * 1.05
