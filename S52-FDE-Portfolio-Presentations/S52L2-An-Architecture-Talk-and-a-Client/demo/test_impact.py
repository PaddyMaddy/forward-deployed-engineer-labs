import json
from pathlib import Path

import impact_calculator as ic

A = json.loads((Path(__file__).resolve().parent / "assumptions.json").read_text())


def test_numbers_add_up():
    r = ic.calculate(A)
    assert r["hours_saved_per_month"] == 3600 and r["staff_saving_usd"] == 187200 and r["call_saving_usd"] == 87750
    assert r["net_benefit_usd_per_month"] == 187200 + 87750 - round(9000 * 0.0087 + 9500)
    assert 4 < r["payback_months"] < 5


def test_every_assumption_has_a_source():
    assert all(v["source"] for v in A.values())


def test_sensitivity_moves_the_right_way():
    s = ic.sensitivity(A, "status_calls_avoided_per_month")
    assert [p for _, p in s] == sorted([p for _, p in s], reverse=True)
