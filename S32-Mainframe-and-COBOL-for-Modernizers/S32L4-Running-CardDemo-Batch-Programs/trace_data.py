"""Trace the data through POSTTRAN (CBTRN02C): what was rejected and why, what changed in every account, and
whether those changes are exactly what the posting rules say (recomputed independently in Python).

    python trace_data.py            (after: python run_jcl.py carddemo/app/jcl/POSTTRAN.jcl)
"""
from __future__ import annotations

import os
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from archaeology.copybook import decode, parse

CD = Path("carddemo/app")
W = Path("work")
TRAN = parse(CD / "cpy" / "CVTRA06Y.cpy")          # daily transaction record, 350 bytes
ACCT = parse(CD / "cpy" / "CVACT01Y.cpy")          # account record, 300 bytes
XREF = parse(CD / "cpy" / "CVACT03Y.cpy")          # card cross-reference, 50 bytes


def fixed(path: Path, size: int) -> list[bytes]:
    data = path.read_bytes()
    return [data[i:i + size] for i in range(0, len(data), size)]


def lines(path: Path, size: int) -> list[bytes]:
    return [x.ljust(size) for x in path.read_bytes().splitlines()]


def unload_accounts(target: Path) -> None:
    env = {**os.environ, "DD_ACCTFILE": str(W / "ACCTDATA.ksds"), "DD_OUTFILE": str(target)}
    subprocess.run(["bin/LOADKSDS", "UACC"], env=env, check=True, capture_output=True)


def rejects() -> list[dict]:
    out = []
    for rec in fixed(W / "DALYREJS.ps", 430):
        t = decode(rec[:350], TRAN)
        out.append({"id": t["DALYTRAN-ID"], "card": t["DALYTRAN-CARD-NUM"], "amount": t["DALYTRAN-AMT"],
                    "reason": int(rec[350:354]), "desc": rec[354:430].decode().strip()})
    return out


def expected_changes(rejected_ids: set[str]) -> dict[int, dict[str, Decimal]]:
    """Posting rules from CBTRN02C 2800-UPDATE-ACCOUNT-REC: balance += amount; amount >= 0 -> cycle credit, else cycle debit."""
    card_to_acct = {decode(r, XREF)["XREF-CARD-NUM"]: int(decode(r, XREF)["XREF-ACCT-ID"]) for r in lines(CD / "data/ASCII/cardxref.txt", 50)}
    exp: dict[int, dict[str, Decimal]] = defaultdict(lambda: {"bal": Decimal(0), "credit": Decimal(0), "debit": Decimal(0)})
    for rec in fixed(W / "DALYTRAN.ps", 350):
        t = decode(rec, TRAN)
        if t["DALYTRAN-ID"] in rejected_ids:
            continue
        e = exp[card_to_acct[t["DALYTRAN-CARD-NUM"]]]
        e["bal"] += t["DALYTRAN-AMT"]
        e["credit" if t["DALYTRAN-AMT"] >= 0 else "debit"] += t["DALYTRAN-AMT"]
    return exp


def actual_changes(before: Path, after: Path) -> dict[int, dict[str, Decimal]]:
    b = {int(r["ACCT-ID"]): r for r in (decode(x, ACCT) for x in lines(before, 300))}
    a = {int(r["ACCT-ID"]): r for r in (decode(x, ACCT) for x in lines(after, 300))}
    return {k: {"bal": a[k]["ACCT-CURR-BAL"] - b[k]["ACCT-CURR-BAL"], "credit": a[k]["ACCT-CURR-CYC-CREDIT"] - b[k]["ACCT-CURR-CYC-CREDIT"],
                "debit": a[k]["ACCT-CURR-CYC-DEBIT"] - b[k]["ACCT-CURR-CYC-DEBIT"]} for k in a}


def main() -> None:
    rj = rejects()
    print(f"== Rejected: {len(rj)} transactions")
    for (reason, desc), n in Counter((r["reason"], r["desc"]) for r in rj).most_common():
        ex = next(r for r in rj if r["reason"] == reason)
        print(f"  {reason} {desc:<44} x{n:<3} e.g. {ex['id']} card {ex['card']} amount {ex['amount']}")
    unload_accounts(W / "ACCTDATA.after.txt")
    exp = expected_changes({r["id"] for r in rj})
    act = actual_changes(W / "ACCTDATA.before.txt", W / "ACCTDATA.after.txt")
    changed = {k: v for k, v in act.items() if any(v.values())}
    bad = [k for k in set(exp) | set(changed) if exp.get(k, {"bal": 0, "credit": 0, "debit": 0}) != act.get(k)]
    print(f"== Accounts: {len(changed)} changed; recomputed from the posting rules: {len(exp)} expected; mismatches: {len(bad)}")
    for k in sorted(changed)[:3]:
        print(f"  account {k:011d}: balance {act[k]['bal']:+}, cycle credit {act[k]['credit']:+}, cycle debit {act[k]['debit']:+}")
    total = sum(v["bal"] for v in exp.values())
    print(f"== Posted amount total {total} = sum of balance changes {sum(v['bal'] for v in changed.values())}")


if __name__ == "__main__":
    main()
