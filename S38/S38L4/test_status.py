import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "tools"))
import status_report  # noqa: E402


def test_rag_and_asks():
    text, rag = status_report.build("2027-02-05", HERE / "data", HERE / "change", HERE / "decisions")
    assert rag == {"overall": "Amber", "schedule": "Amber", "scope": "Green", "risk": "Amber", "overdue": ["I-03"], "pending": ["CR-003"]}
    assert text == (HERE / "status" / "weekly_status_2027-02-05.md").read_text(encoding="utf-8")


def test_an_old_pending_change_turns_scope_amber():
    _, rag = status_report.build("2027-02-12", HERE / "data", HERE / "change", HERE / "decisions")
    assert rag["scope"] == "Amber"


def test_business_days():
    assert status_report.business_days("2027-03-01", "2027-03-03") == 2
    assert status_report.business_days("2027-03-05", "2027-03-08") == 1
