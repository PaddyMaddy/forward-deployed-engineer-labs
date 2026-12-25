"""Reconcile the SQL tables against the source files: record counts, control totals and a hash per record.

    python -m migration.reconcile --db out/cardops.db
Exit code 1 on any difference. The report is what the batch lead signs before a cutover.
"""
from __future__ import annotations

import argparse
import hashlib
import sqlite3
import sys
from decimal import Decimal
from pathlib import Path

from .load_sql import ROOT, TABLES, rows

MONEY = {"account": "curr_bal", "category_balance": "bal", "disclosure_group": "int_rate"}
KEYS = {"account": ["acct_id"], "category_balance": ["acct_id", "type_cd", "cat_cd"], "disclosure_group": ["group_id", "type_cd", "cat_cd"]}


def canon(rec: dict, cols: list[str]) -> str:
    """One canonical text per record: same text on both sides = same data (money keeps its 2 decimals)."""
    return "|".join(str(rec[c]) for c in cols)


def reconcile(db: str, data: Path = ROOT / "legacy" / "data", cpy: Path = ROOT / "legacy" / "cpy") -> list[dict]:
    con = sqlite3.connect(db)
    con.row_factory = sqlite3.Row
    report = []
    for table, (fname, cname, cols) in TABLES.items():
        names = [c for c in cols if c]
        src = rows(data / fname, cpy / cname, cols)
        tgt = [dict(r) for r in con.execute(f"SELECT {', '.join(names)} FROM {table}")]
        key = lambda r: tuple(str(r[k]) for k in KEYS[table])
        sh = {key(r): hashlib.sha256(canon(r, names).encode()).hexdigest() for r in src}
        th = {key(r): hashlib.sha256(canon(r, names).encode()).hexdigest() for r in tgt}
        m = MONEY[table]
        report.append({"table": table, "source_rows": len(src), "target_rows": len(tgt),
                       "source_total": sum(Decimal(str(r[m])) for r in src), "target_total": sum(Decimal(str(r[m])) for r in tgt),
                       "missing": sorted(set(sh) - set(th)), "extra": sorted(set(th) - set(sh)),
                       "changed": sorted(k for k in sh.keys() & th.keys() if sh[k] != th[k])})
    con.close()
    return report


def ok(r: dict) -> bool:
    return r["source_rows"] == r["target_rows"] and r["source_total"] == r["target_total"] and not (r["missing"] or r["extra"] or r["changed"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "out" / "cardops.db"))
    rep = reconcile(ap.parse_args().db)
    print(f"{'table':<18}{'rows src/tgt':>14}{'control total src/tgt':>30}  hashes")
    for r in rep:
        print(f"{r['table']:<18}{str(r['source_rows']) + '/' + str(r['target_rows']):>14}{str(r['source_total']) + ' / ' + str(r['target_total']):>30}  "
              f"{'all match' if not (r['missing'] or r['extra'] or r['changed']) else 'missing ' + str(r['missing']) + ' extra ' + str(r['extra']) + ' changed ' + str(r['changed'])}")
    good = all(ok(r) for r in rep)
    print("RECONCILED" if good else "NOT RECONCILED")
    sys.exit(0 if good else 1)
