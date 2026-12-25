from pathlib import Path

import yaml

from burn_replay import month, replay
from gen_rules import rules
from slo_calc import Budget, burn_threshold_check, load, parse_prometheus, slis


def test_budget_numbers():
    b = Budget(0.995, 30)
    assert b.error_budget == 0.005 and round(b.budget_minutes) == 216 and b.allowed_bad(1_000_000) == 5000
    assert round(b.burn_rate(0.072), 6) == 14.4


def test_alert_thresholds_spend_the_documented_budget():
    cfg = load()
    assert [round(burn_threshold_check(r, 30), 2) for r in cfg["alerting"]] == [r["budget_spent"] for r in cfg["alerting"]]


def test_committed_rules_match_the_slo_file():
    committed = yaml.safe_load(open(Path(__file__).parent.parent / "prometheus/slo-rules.yml", encoding="utf-8"))
    assert committed == rules(load())
    fast = committed["groups"][1]["rules"][0]
    assert fast["alert"] == "AnswerErrorBudgetFastBurn" and "> 0.072 and" in fast["expr"]


def test_replay_pages_on_the_outage_and_tickets_the_slow_leak():
    events = replay(month(), load())
    assert any(e.startswith("day 12") and "FIRING   page   14.4x" in e for e in events)
    assert any("FIRING   ticket 1x over 3d" in e for e in events)
    assert not any("FIRING" in e and e.startswith(("day  1 ", "day  5 ")) for e in events)


def test_sli_from_prometheus_text():
    text = """# HELP http_requests_total HTTP requests
http_requests_total{route="/answer",code="200"} 190.0
http_requests_total{route="/answer",code="503"} 10.0
http_request_duration_seconds_bucket{route="/answer",le="2.0"} 180.0
"""
    s = slis(parse_prometheus(text))
    assert s == {"total": 200, "bad": 10, "availability": 0.95, "under_2s": 0.9}
