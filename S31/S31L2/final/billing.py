"""billing.py with two seams, behaviour unchanged:
- the clock is a parameter (default: today), so tests can choose December;
- the print goes through an injectable `out` function, so tests (and the new service) can silence it.
These are the smallest changes that make the code testable; real refactoring comes after the golden master."""
import datetime

RATES = {"STD": 0.0199, "GOLD": 0.0149, "STAFF": 0.0}
LATE_FEE = 25


def statement(acct_type, balance, payments, due_day, paid_day, promo=False, today=None, out=print):
    today = today or datetime.date.today()
    if acct_type not in RATES:
        acct_type = "STD"
    rate = RATES[acct_type]
    if promo and today.month == 12:
        rate = rate / 2
    unpaid = balance - payments
    fee = 0
    if paid_day > due_day and unpaid > 0:
        fee = LATE_FEE
        if acct_type == "GOLD":
            fee = 0
    if unpaid < 0:
        unpaid = 0
    interest = round(unpaid * rate, 2)
    if interest < 0.5:
        interest = 0
    total = unpaid + interest + fee
    out("STATEMENT", acct_type, balance, payments, "->", total)
    return {"interest": interest, "fee": fee, "total": round(total, 2)}
