import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import hypercare_report  # noqa: E402
import readiness  # noqa: E402
import uat_report  # noqa: E402


def test_uat_cycles():
    assert uat_report.report(HERE / "uat", 1, "2027-06-09")["go"] is False
    r = uat_report.report(HERE / "uat", 2, "2027-06-18")
    assert r["go"] is True and r["open"]["S4"] == ["PD-04"]


def test_go_live_ready():
    assert readiness.readiness(HERE / "golive" / "go_live_checklist.csv", "2027-06-19")["go"] is True


def test_hypercare_exit_on_4_july_but_not_on_28_june():
    r = hypercare_report.report(HERE / "hypercare" / "incidents.csv", HERE / "hypercare" / "daily_kpi.csv", "0.80", "2027-07-04")
    assert r["exit"] is True and r["summary"]["Sev1"] == {"count": 1, "mtta_min": 7, "mttr_h": 2.6}
    early = hypercare_report.report(HERE / "hypercare" / "incidents.csv", HERE / "hypercare" / "daily_kpi.csv", "0.80", "2027-06-28")
    assert early["checks"]["no Sev1 in the last 7 days"] is False
    assert hypercare_report.markdown(r, "2027-07-04") == (HERE / "final" / "hypercare_report.md").read_text(encoding="utf-8")
