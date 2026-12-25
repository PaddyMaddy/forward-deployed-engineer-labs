# billing.py - monthly statement fees for card accounts (legacy, 2009). Works. Nobody dares to touch it.
import datetime

RATES = {"STD": 0.0199, "GOLD": 0.0149, "STAFF": 0.0}
LATE_FEE = 25


def statement(acct_type, balance, payments, due_day, paid_day, promo=False):
    today = datetime.date.today()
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
    print("STATEMENT", acct_type, balance, payments, "->", total)
    return {"interest": interest, "fee": fee, "total": round(total, 2)}
