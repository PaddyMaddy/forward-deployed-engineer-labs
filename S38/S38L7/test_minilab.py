import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import capacity  # noqa: E402
import sprint_sim  # noqa: E402

K = HERE / "kit"


def test_capacity_and_plan():
    p = capacity.plan(K / "team_availability.csv", K / "history.json", K / "sprint3_candidates.csv")
    assert (p["developer_days"], str(p["points_per_ideal_day"]), p["capacity"], p["committed"]) == (28, "1.20", 23, 23)
    assert [r["key"] for r in p["skipped"]] == ["CP-21", "CP-23"]


def test_sprint_replay():
    r = sprint_sim.simulate(HERE / "final" / "sprint3_plan.csv", K / "sprint3_events.csv")
    assert r["remaining"] == [23, 22, 22, 19, 19, 21, 18, 15, 13, 5, 3]
    assert (r["done"], r["done_committed"], r["added"]) == (22, 20, 2)
    assert r["blocked_days"] == {"CP-18": 2} and r["carry_over"][0][0] == "CP-27"
    assert sprint_sim.report("CP Sprint 3", r) == (HERE / "final" / "sprint3_report.md").read_text(encoding="utf-8")
