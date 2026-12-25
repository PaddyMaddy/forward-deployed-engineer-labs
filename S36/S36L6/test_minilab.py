import subprocess
import sys
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
sys.path.insert(0, str(HERE / "final" / "model"))
import check_plan  # noqa: E402
import cost_model as cm  # noqa: E402
import estimate as est  # noqa: E402
import raid_report  # noqa: E402


def test_reference_plan_is_complete_and_starter_is_not():
    assert check_plan.check(HERE / "final" / "pilot_plan.md") == []
    gaps = check_plan.check(HERE / "starter" / "pilot_plan.md")
    assert "only 0 success metric(s) (need at least 3)" in gaps and "section 'Stop rules' is empty" in gaps


def test_fees_and_model(tmp_path):
    e = est.estimate(HERE / "final" / "model" / "estimate.csv", HERE / "final" / "model" / "day_rates.csv")
    a, raw = cm.load(HERE / "final" / "model" / "assumptions.csv")
    assert a["paddymaddy_fees_usd"] == e["fees_usd"]
    d = cm.derived(a)
    assert d["new_aht_min"] == D("3.250")                      # 0.5*1.5 + 0.5*5.0
    s = cm.summary(a, d, cm.monthly(a, d))
    r = subprocess.run([sys.executable, "final/model/cost_model.py", "final/model/assumptions.csv", str(tmp_path)], cwd=HERE, capture_output=True, text=True, check=True)
    assert f"month {s['payback_month']}" in r.stdout
    assert (tmp_path / "summary.md").read_text(encoding="utf-8") == (HERE / "final" / "out" / "summary.md").read_text(encoding="utf-8")


def test_raid_has_owners_and_dates():
    out = raid_report.report(HERE / "final" / "raid" / "raid_log.csv", "2027-04-21")
    assert out["incomplete"] == [] and out["top_risks"][0][1] == "R-01"
