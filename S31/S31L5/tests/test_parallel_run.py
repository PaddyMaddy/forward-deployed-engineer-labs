import json

import pytest

import invoice_service
import replay
from equivalence import compare
from ramp import decide


def stats(n, match, errors=0, new_ms=10.0, legacy_ms=10.0):
    return {"compared": n, "match": match, "mismatch": n - match, "new_errors": errors, "new_ms": [new_ms] * n, "legacy_ms": [legacy_ms] * n}


def test_equivalence_ignores_order_and_source():
    a = {"SOURCE": "monolith", "COUNT": 2, "ROWS": [{"INV_NO": "B", "TAX_CTS": 1}, {"INV_NO": "A", "TAX_CTS": 2}]}
    b = {"SOURCE": "new", "COUNT": 2, "ROWS": [{"INV_NO": "A", "TAX_CTS": 2.0}, {"INV_NO": "B", "TAX_CTS": 1}]}
    assert compare(a, b) == []
    assert compare(a, {**b, "COUNT": 1}) == ["$.COUNT: 2 != 1"]


@pytest.mark.parametrize("s, current, nxt", [
    (stats(300, 300), 5, 25), (stats(100, 100), 5, 5), (stats(300, 299), 25, 25),
    (stats(300, 300, errors=1), 50, 0), (stats(300, 250), 25, 0), (stats(300, 300, new_ms=30), 5, 5)])
def test_ramp_policy(s, current, nxt):
    assert decide(s, current)[0] == nxt


def test_replay_with_the_bug_holds_then_rolls_back(monkeypatch):
    monkeypatch.setattr(invoice_service, "HIDE_PAID", True)
    r = replay.main(25)
    assert r["stats"]["mismatch"] > 0 and r["next"] == 0


def test_replay_fixed_release_advances(monkeypatch):
    monkeypatch.setattr(invoice_service, "HIDE_PAID", False)
    r = replay.main(5)
    assert r["stats"]["compared"] == 300 and r["stats"]["match"] == 300 and r["next"] == 25
