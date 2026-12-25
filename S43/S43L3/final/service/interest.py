"""The interest capability, rebuilt in Python from the INTCALC business rules (BR-1 to BR-5).

    python -m service.interest --date 2026-11-30 --data legacy/data --out out/python
Writes ACCTOUT.dat and TRANOUT.dat in the same record layouts as the COBOL batch, so the two can be compared byte by byte.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from datetime import datetime
from decimal import ROUND_DOWN, Decimal
from pathlib import Path

from .records import read_file, write_file

CENT = Decimal("0.01")


def monthly_interest(balance: Decimal, annual_rate: Decimal) -> Decimal:
    """BR-1: balance * rate / 1200, truncated toward zero to cents (COBOL COMPUTE without ROUNDED)."""
    return (balance * annual_rate / Decimal(1200)).quantize(CENT, rounding=ROUND_DOWN)


def find_rate(rates: dict, group: str, type_cd: str, cat_cd: int) -> tuple[Decimal, bool]:
    """BR-2: exact group first, then the DEFAULT group. Returns (rate, used_default)."""
    if (group, type_cd, cat_cd) in rates:
        return rates[(group, type_cd, cat_cd)], False
    if ("DEFAULT", type_cd, cat_cd) in rates:
        return rates[("DEFAULT", type_cd, cat_cd)], True
    raise LookupError(f"no DEFAULT rate for {type_cd}/{cat_cd:04d}")


@dataclass
class RunResult:
    accounts: list[dict]
    transactions: list[dict]
    stats: dict = field(default_factory=dict)


def run(balances: list[dict], disclosure: list[dict], accounts: list[dict], run_date: str, ts: str | None = None) -> RunResult:
    ts = ts or datetime.now().strftime("%Y-%m-%d-%H.%M.%S.%f")[:22] + "0000"
    rates = {(d["group_id"], d["type_cd"], d["cat_cd"]): d["int_rate"] for d in disclosure}
    by_acct: dict[int, list[dict]] = {}
    for b in balances:
        by_acct.setdefault(b["acct_id"], []).append(b)
    known = {a["acct_id"] for a in accounts}
    stats = {"balance_rows": len(balances), "accounts": len(accounts), "updated": 0, "transactions": 0, "default_used": 0,
             "orphans": sum(len(v) for k, v in by_acct.items() if k not in known), "total_interest": Decimal("0.00")}
    out_accounts, trans, seq = [], [], 0
    for acct in accounts:
        acct = dict(acct)
        rows = by_acct.get(acct["acct_id"], [])
        total = Decimal("0.00")
        for b in rows:
            rate, used_default = find_rate(rates, acct["group_id"], b["type_cd"], b["cat_cd"])
            stats["default_used"] += used_default
            if rate == 0:                                    # BR-3
                continue
            amt = monthly_interest(b["bal"], rate)
            total += amt
            seq += 1
            trans.append({"tran_id": f"{run_date}{seq:06d}", "type_cd": "01", "cat_cd": 5, "source": "System",     # BR-4
                          "desc": f"Int. for a/c {acct['acct_id']:011d}", "amt": amt, "card_num": acct["card_num"],
                          "acct_id": acct["acct_id"], "proc_ts": ts})
        if rows:                                             # BR-5
            acct["curr_bal"] = acct["curr_bal"] + total
            acct["cyc_credit"] = acct["cyc_debit"] = Decimal("0.00")
            stats["updated"] += 1
        stats["total_interest"] += total
        out_accounts.append(acct)
    stats["transactions"] = len(trans)
    return RunResult(out_accounts, trans, stats)


def run_files(data: Path, out: Path, run_date: str) -> RunResult:
    r = run(read_file(data / "TCATBAL.dat", "TCATBAL"), read_file(data / "DISCGRP.dat", "DISCGRP"),
            read_file(data / "ACCTDATA.dat", "ACCOUNT"), run_date)
    out.mkdir(parents=True, exist_ok=True)
    write_file(out / "ACCTOUT.dat", r.accounts, "ACCOUNT")
    write_file(out / "TRANOUT.dat", r.transactions, "TRAN")
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default="2026-11-30")
    ap.add_argument("--data", default="legacy/data")
    ap.add_argument("--out", default="out/python")
    a = ap.parse_args()
    s = run_files(Path(a.data), Path(a.out), a.date).stats
    print(f"run date {a.date}: {s['balance_rows']} balance rows, accounts {s['accounts']}/{s['updated']} updated, "
          f"{s['transactions']} transactions, DEFAULT used {s['default_used']}, orphans {s['orphans']}, total interest {s['total_interest']}")
