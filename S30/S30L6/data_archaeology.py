"""Data archaeology on CardDemo: account record layout, decoded records, a proposed PostgreSQL table, and the
data lineage of the nightly batch jobs.

    python get_carddemo.py && python data_archaeology.py
"""
from __future__ import annotations

from pathlib import Path

from archaeology.copybook import ddl, decode, describe, parse
from archaeology.jcl import lineage

CD = Path("carddemo/app")


def main() -> None:
    acct = parse(CD / "cpy" / "CVACT01Y.cpy")
    print("== Layout of ACCOUNT-RECORD (CVACT01Y)")
    print(describe(acct))
    print("\n== First two records of acctdata.txt, decoded")
    for line in (CD / "data" / "ASCII" / "acctdata.txt").read_bytes().splitlines()[:2]:
        rec = decode(line.ljust(acct.size), acct)
        print({k: str(v) for k, v in rec.items()})
    print("\n== Proposed table")
    print(ddl(acct, "card.account"))
    for job in ("POSTTRAN", "INTCALC"):
        print(f"\n== Lineage of {job}.jcl")
        for r in lineage(CD / "jcl" / f"{job}.jcl", CD / "cbl"):
            print(f"{r['step']:<8}{r['program']:<10}{r['dd']:<10}{r['direction']:<9}{r['dataset']}")


if __name__ == "__main__":
    main()
