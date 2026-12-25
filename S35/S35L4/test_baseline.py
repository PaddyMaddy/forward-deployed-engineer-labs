import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import baseline  # noqa: E402

D = HERE / "data"


def run():
    return baseline.baseline(D / "params.json", D / "time_motion_2026-12-08.csv", D / "qa_sample_2026-11.csv", D / "tat_sample_2026-11.csv")


def test_effort_and_cost_match_the_hand_calculation():
    P, b = run()
    assert b["aht_min"] == Decimal("14.00")
    assert b["intake_hours_month"] == Decimal("4200.0")              # 18,000 x 14 / 60
    assert b["intake_cost_month"] == Decimal("151200.00")            # x $36.00
    assert b["error_rate_pct"] == Decimal("6.5") and b["rework_min"] == Decimal("25.0")
    assert b["rework_hours_month"] == Decimal("487.5")               # 18,000 x 6.5% x 25 / 60
    assert b["total_cost_month"] == Decimal("168750.00")
    assert b["cost_per_claim"] == Decimal("9.38")


def test_turnaround_and_completeness():
    _, b = run()
    assert (b["tat_median"], b["tat_p90"]) == (Decimal("2.6"), Decimal("5.0"))
    assert b["incomplete_first_time_pct"] == Decimal("22.0")


def test_dollar_format():
    assert baseline.usd(168750) == "$168,750"
    assert baseline.usd(2025000) == "$2,025,000"
    assert baseline.usd(36) == "$36"


def test_report_file_is_current():
    P, b = run()
    assert baseline.report(P, b) == (HERE / "baseline_report.md").read_text(encoding="utf-8")
