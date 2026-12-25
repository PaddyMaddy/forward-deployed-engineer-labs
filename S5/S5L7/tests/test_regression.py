"""API regression tests: run the client against the mock ServiceNow and compare with a stored golden answer."""
import json
from pathlib import Path

GOLDEN = Path(__file__).parent / "golden" / "open_incidents.json"


def test_open_incidents_match_golden(client):
    got = [{k: r[k] for k in ("number", "short_description", "priority", "state")} for r in client.open_incidents()]
    assert got == json.loads(GOLDEN.read_text(encoding="utf-8"))


def test_create_then_note_round_trip(client):
    inc = client.create_incident("Printer offline on floor 3", "maddy", priority="3")
    assert inc["number"].startswith("INC") and inc["state"] == "1"
    updated = client.add_work_note(inc["sys_id"], "Toner replaced")
    assert "Toner replaced" in updated["work_notes"]
    assert inc["number"] in [r["number"] for r in client.open_incidents()]
