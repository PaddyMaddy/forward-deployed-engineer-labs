import shutil
import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import baseline  # noqa: E402
import discovery_check  # noqa: E402
import opportunity_score  # noqa: E402


def test_reference_analysis_is_consistent(tmp_path):
    shutil.copytree(HERE / "final" / "analysis", tmp_path / "a")
    problems, grid, tacit, counts = discovery_check.run(tmp_path / "a")
    assert problems == [] and counts == (7, 10, 8) and len(tacit) == 4


def test_baseline_numbers_used_in_the_canvas():
    P, b = baseline.baseline(HERE / "data" / "params.json", HERE / "data" / "time_motion_priorauth.csv", None, HERE / "data" / "decision_time_priorauth.csv")
    assert b["aht_min"] == Decimal("11.00")
    assert (b["tat_median"], b["tat_p90"]) == (Decimal("38.0"), Decimal("65.9"))
    assert b["within_sla_pct"] == Decimal("12.0")
    assert b["total_cost_month"] == Decimal("47666.67")           # 6,500 x 11 / 60 x $40
    assert baseline.report(P, b) == (HERE / "final" / "baseline_report.md").read_text(encoding="utf-8")


def test_opportunity_ranking():
    ranked = opportunity_score.score(HERE / "final" / "opportunities.csv")
    assert [r[0] for r in ranked][:3] == ["O2", "O1", "O3"]
    assert ranked[-1][0] == "O5" and ranked[-1][4] == "not now"
    assert {r[0]: str(r[3]) for r in ranked}["O7"] == "2.45"
