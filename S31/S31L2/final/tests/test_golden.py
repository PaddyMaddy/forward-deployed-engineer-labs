"""The golden master (recorded here from the legacy code) guards every change."""
import datetime

import pytest

import billing
import billing_v2
import golden_master as gm


@pytest.fixture(scope="module")
def master(tmp_path_factory):
    path = tmp_path_factory.mktemp("golden") / "statement_master.json"
    assert gm.record(path) == 576
    return path


def test_seamed_legacy_matches_master(master):
    assert gm.check(billing.statement, master) == []


def test_refactored_matches_master(master):
    assert gm.check(billing_v2.statement, master) == []


def test_december_promo_halves_the_rate():
    nov = billing_v2.statement("STD", 1000, 0, 10, 5, promo=True, today=datetime.date(2026, 11, 30))
    dec = billing_v2.statement("STD", 1000, 0, 10, 5, promo=True, today=datetime.date(2026, 12, 15))
    assert (nov["interest"], dec["interest"]) == (19.9, 9.95)


@pytest.mark.parametrize("acct, fee", [("STD", 25), ("GOLD", 0)])
def test_rule_gold_never_pays_late_fee(acct, fee):
    assert billing_v2.statement(acct, 100, 0, 10, 25, today=datetime.date(2026, 11, 30))["fee"] == fee


def test_a_wrong_refactoring_is_caught(master):
    def broken(**kw):                       # "harmless" change: keep interest below 0.50 instead of dropping it
        r = billing_v2.statement(**kw)
        return r if r["interest"] or kw["balance"] != 20 else {**r, "interest": 0.4}
    assert len(gm.check(broken, master)) > 0
