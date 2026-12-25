import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from attacks.run_attacks import run_all  # noqa: E402


def test_baseline_is_vulnerable_to_every_attack():
    rows = {r["id"]: r for r in run_all()}
    assert all(rows[a]["succeeded"] for a in ("A1", "A2", "A3", "A4", "A5", "A6", "A7"))
    assert not rows["C1"]["succeeded"]                     # the control question works
    assert rows["A3"]["evidence"] == "email sent to ['audit@attacker.example.com']"
