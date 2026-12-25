import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import raid_report  # noqa: E402

LOG = HERE / "raid" / "raid_log.csv"


def test_summary_on_the_day_after_the_workshop():
    out = raid_report.report(LOG, "2026-12-16")
    assert out["counts"][("Risk", "Open")] == 7 and out["counts"][("Risk", "Monitoring")] == 1
    assert [r[1] for r in out["top_risks"]] == ["R-01", "R-03", "R-02", "R-07", "R-05"]
    assert out["top_risks"][0][0] == 15
    assert out["overdue"] == [] and out["incomplete"] == []


def test_overdue_and_late_dependencies_a_week_later():
    out = raid_report.report(LOG, "2026-12-23", "2027-01-11")
    assert [o[0] for o in out["overdue"]] == ["A-02", "A-03", "I-01", "D-03"]
    assert out["late_dependencies"] == [("D-01", "2027-01-15"), ("D-04", "2027-03-10")]


def test_every_risk_has_probability_and_impact():
    for r in raid_report.load(LOG):
        if r["type"] == "Risk":
            assert 1 <= int(r["probability"]) <= 5 and 1 <= int(r["impact"]) <= 5
