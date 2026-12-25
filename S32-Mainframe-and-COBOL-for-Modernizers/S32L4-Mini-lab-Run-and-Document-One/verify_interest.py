"""Verify INTCALC (CBACT04C) independently: recompute every interest transaction from the category balances and
the disclosure-group rates, and the account updates, then compare with what the COBOL program wrote.

Rules (traced to CBACT04C): rate = DISCGRP(account group, type, category), else DISCGRP('DEFAULT', type, category);
monthly interest = TRAN-CAT-BAL * rate / 1200, truncated to 2 decimals (COMPUTE without ROUNDED);
account balance += total interest; cycle credit and debit are reset to 0.

    python verify_interest.py
"""
from __future__ import annotations

import re
from collections import defaultdict
from decimal import ROUND_DOWN, Decimal
from pathlib import Path

from archaeology.copybook import decode, parse

CD, W = Path("carddemo/app"), Path("work")
TCAT = parse(CD / "cpy" / "CVTRA01Y.cpy")
DISC = parse(CD / "cpy" / "CVTRA02Y.cpy")
ACCT = parse(CD / "cpy" / "CVACT01Y.cpy")
TRAN = parse(CD / "cpy" / "CVTRA05Y.cpy")


def rows(path: Path, size: int, fixed: bool = False) -> list[bytes]:
    data = path.read_bytes()
    return [data[i:i + size] for i in range(0, len(data), size)] if fixed else [x.ljust(size) for x in data.splitlines()]


def expected() -> tuple[dict[int, Decimal], int]:
    rates = {(r["DIS-ACCT-GROUP-ID"], r["DIS-TRAN-TYPE-CD"], int(r["DIS-TRAN-CAT-CD"])): r["DIS-INT-RATE"]
             for r in (decode(x, DISC) for x in rows(CD / "data/ASCII/discgrp.txt", 50))}
    groups = {int(a["ACCT-ID"]): a["ACCT-GROUP-ID"] for a in (decode(x, ACCT) for x in rows(W / "ACCTDATA.before_intcalc.txt", 300))}
    out, defaults = defaultdict(Decimal), 0
    for t in (decode(x, TCAT) for x in rows(W / "TCATBALF.before_intcalc.txt", 50)):
        acct, key = int(t["TRANCAT-ACCT-ID"]), (t["TRANCAT-TYPE-CD"], int(t["TRANCAT-CD"]))
        rate = rates.get((groups.get(acct, ""), *key))
        if rate is None:
            defaults += 1
            rate = rates.get(("DEFAULT", *key), Decimal(0))
        if rate != 0:
            out[acct] += (t["TRAN-CAT-BAL"] * rate / 1200).quantize(Decimal("0.01"), rounding=ROUND_DOWN)
    return dict(out), defaults


def actual() -> dict[int, Decimal]:
    out = defaultdict(Decimal)
    for t in (decode(x, TRAN) for x in rows(W / "SYSTRAN.ps", 350, fixed=True)):
        out[int(re.search(r"a/c (\d+)", t["TRAN-DESC"]).group(1))] += t["TRAN-AMT"]   # desc is padded with X'00', not spaces
    return dict(out)


def accounts_after_ok(exp: dict[int, Decimal]) -> tuple[int, int, list[int]]:
    before = {int(a["ACCT-ID"]): a for a in (decode(x, ACCT) for x in rows(W / "ACCTDATA.before_intcalc.txt", 300))}
    after = {int(a["ACCT-ID"]): a for a in (decode(x, ACCT) for x in rows(W / "ACCTDATA.after_intcalc.txt", 300))}
    bad = [k for k in sorted(exp) if not (after[k]["ACCT-CURR-BAL"] - before[k]["ACCT-CURR-BAL"] == exp[k]
                                          and after[k]["ACCT-CURR-CYC-CREDIT"] == 0 and after[k]["ACCT-CURR-CYC-DEBIT"] == 0)]
    return len(exp) - len(bad), len(exp), bad


def main() -> dict:
    exp, defaults = expected()
    act = actual()
    diffs = {k: (exp.get(k), act.get(k)) for k in set(exp) | set(act) if exp.get(k) != act.get(k)}
    ok, n, bad = accounts_after_ok(exp)
    print(f"interest transactions written by CBACT04C: {sum(1 for _ in rows(W / 'SYSTRAN.ps', 350, True))}")
    print(f"accounts with interest: expected {len(exp)}, written {len(act)}, differences {len(diffs)}")
    print(f"total interest: expected {sum(exp.values())}, written {sum(act.values())}")
    print(f"category balances that fell back to the DEFAULT disclosure group: {defaults}")
    print(f"account records updated as the rules say (balance + interest, cycle totals reset): {ok}/{n}"
          + (f"  NOT updated: {bad}" if bad else ""))
    for k, (e, a) in list(diffs.items())[:5]:
        print(f"  account {k}: expected {e}, written {a}")
    return {"expected": exp, "actual": act, "diffs": diffs, "defaults": defaults, "accounts_ok": ok, "accounts": n, "not_updated": bad}


if __name__ == "__main__":
    main()
