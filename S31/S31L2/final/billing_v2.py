"""billing_v2.py: the refactored version (clear names, Decimal money, one rule per function).
It must produce exactly the golden master's outputs, including the odd ones (GOLD never pays a late fee,
interest under 0.50 is dropped, unknown account types are treated as STD)."""
from __future__ import annotations

import datetime
from decimal import ROUND_HALF_EVEN, Decimal

RATES = {"STD": Decimal("0.0199"), "GOLD": Decimal("0.0149"), "STAFF": Decimal("0")}
LATE_FEE = Decimal("25")
MIN_INTEREST = Decimal("0.5")


def monthly_rate(acct_type: str, promo: bool, today: datetime.date) -> Decimal:
    rate = RATES.get(acct_type, RATES["STD"])
    return rate / 2 if promo and today.month == 12 else rate


def late_fee(acct_type: str, unpaid: Decimal, due_day: int, paid_day: int) -> Decimal:
    if paid_day > due_day and unpaid > 0 and acct_type != "GOLD":
        return LATE_FEE
    return Decimal("0")


def interest_on(unpaid: Decimal, rate: Decimal) -> Decimal:
    value = (unpaid * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)   # same rounding as Python round()
    return value if value >= MIN_INTEREST else Decimal("0")


def statement(acct_type, balance, payments, due_day, paid_day, promo=False, today=None, out=None):
    today = today or datetime.date.today()
    acct = acct_type if acct_type in RATES else "STD"
    unpaid = Decimal(str(balance)) - Decimal(str(payments))
    fee = late_fee(acct, unpaid, due_day, paid_day)
    unpaid = max(unpaid, Decimal("0"))
    interest = interest_on(unpaid, monthly_rate(acct_type, promo, today))
    total = (unpaid + interest + fee).quantize(Decimal("0.01"))
    if out:
        out("STATEMENT", acct, balance, payments, "->", total)
    return {"interest": _num(interest), "fee": _num(fee), "total": _num(total)}


def _num(d: Decimal):
    """Return int or float like the legacy code did (the golden master compares JSON values)."""
    return int(d) if d == d.to_integral_value() else float(d)
