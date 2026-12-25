import sys
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import kpi_tracker  # noqa: E402


def test_pilot_exit_and_savings():
    r = kpi_tracker.track(HERE / "kpi" / "weekly_kpis.csv", HERE / "kpi" / "params.json")
    assert r["go"] is True
    assert r["exit"]["intake effort (last 4 weeks)"][0] == D("4.48")
    assert r["weeks"][0]["saving_per_claim"] == D("4.20")         # 9.375 - (7.9/60*36 + 0.029*25/60*36)
    assert r["savings"] == SAVINGS and r["vs_plan_pct"] == VS_PLAN
    assert kpi_tracker.report(r) == (HERE / "kpi" / "kpi_report.md").read_text(encoding="utf-8")


def test_handover_checklist_is_complete():
    import csv
    rows = list(csv.DictReader(open(HERE / "handover" / "handover_checklist.csv", encoding="utf-8")))
    assert all(r["status"] == "Done" and r["evidence"] for r in rows)


SAVINGS, VS_PLAN = D("73965"), D("82.6")
