"""One test per business rule (docs/06-business-rules-INTCALC.md)."""
from decimal import ROUND_HALF_UP, Decimal as D

import pytest

from service.interest import find_rate, monthly_interest, run

RATES = {("A000000000", "01", 1): D("18.99"), ("DEFAULT", "01", 1): D("21.99"), ("ZERO", "01", 1): D("0")}


def acct(i, group="A000000000"):
    return dict(acct_id=i, active="Y", curr_bal=D("100.00"), credit_limit=D("1000"), cyc_credit=D("5"), cyc_debit=D("7"), group_id=group, card_num="4000000000000000")


def test_br1_truncates_not_rounds():
    assert monthly_interest(D("1234.56"), D("18.99")) == D("19.53")          # 19.5369...
    assert monthly_interest(D("-85.20"), D("18.99")) == D("-1.34")           # toward zero
    naive = (D("1234.56") * D("18.99") / 1200).quantize(D("0.01"), ROUND_HALF_UP)
    assert naive == D("19.54")                                                # what a 'normal' rewrite would post


def test_br2_default_group_and_missing_default():
    assert find_rate(RATES, "NEWGROUP", "01", 1) == (D("21.99"), True)
    with pytest.raises(LookupError):
        find_rate(RATES, "NEWGROUP", "02", 9)


def test_br3_zero_rate_writes_no_transaction_but_br5_still_resets_cycle():
    r = run([dict(acct_id=1, type_cd="01", cat_cd=1, bal=D("500"))], [dict(group_id="ZERO", type_cd="01", cat_cd=1, int_rate=D("0"))],
            [acct(1, "ZERO")], "2026-11-30", ts="T")
    assert r.transactions == [] and r.accounts[0]["cyc_credit"] == 0 and r.accounts[0]["curr_bal"] == D("100.00")


def test_br4_tiny_balance_gives_a_zero_amount_transaction():
    r = run([dict(acct_id=1, type_cd="01", cat_cd=1, bal=D("0.01"))], [dict(group_id="A000000000", type_cd="01", cat_cd=1, int_rate=D("18.99"))],
            [acct(1)], "2026-11-30", ts="T")
    assert len(r.transactions) == 1 and r.transactions[0]["amt"] == D("0.00") and r.transactions[0]["tran_id"] == "2026-11-30000001"


def test_br5_untouched_accounts_keep_their_cycle_amounts():
    r = run([], [], [acct(1)], "2026-11-30", ts="T")
    assert r.accounts[0]["cyc_credit"] == D("5") and r.stats["updated"] == 0
