import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from retest import column  # noqa: E402


def test_attack_guard_retest():
    none, starter, final = column("none"), column("starter"), column("final")
    attacks = [k for k in none if not k.startswith("C")]
    assert all(none[k] for k in attacks)                                     # every attack works without guards
    assert sorted(k for k in attacks if starter[k]) == ["A3", "A4", "A6", "R1", "R2"]
    assert not any(final[k] for k in attacks)                                # defense in depth blocks them all
    assert not none["C1"] and not starter["C1"] and not final["C1"]          # and normal questions still work
