"""Load the VSAM-style files into SQL using layouts read from the copybooks.

    python -m migration.load_sql --db out/cardops.db
This lab uses SQLite (no PostgreSQL server needed); the same DDL runs on PostgreSQL (migration/schema_postgres.sql) and
psql's \\copy or a COPY FROM STDIN loader replaces the INSERTs there. SQLite has no exact NUMERIC, so money is stored as
decimal text here; PostgreSQL NUMERIC is exact.
"""
from __future__ import annotations

import argparse
import re
import sqlite3
from pathlib import Path

from service.zoned import decode

from .copybook import layout

ROOT = Path(__file__).resolve().parents[1]
TABLES = {  # table: (data file, copybook, column per copybook field; None = skip)
    "account": ("ACCTDATA.dat", "PMACCT.cpy", ["acct_id", "active", "curr_bal", "credit_limit", "cyc_credit", "cyc_debit", "group_id", "card_num", None]),
    "category_balance": ("TCATBAL.dat", "PMTCBAL.cpy", ["acct_id", "type_cd", "cat_cd", "bal", None]),
    "disclosure_group": ("DISCGRP.dat", "PMDISGRP.cpy", ["group_id", "type_cd", "cat_cd", "int_rate", None]),
}


def rows(data: Path, cpy: Path, columns: list) -> list[dict]:
    fields = layout(cpy.read_text(encoding="utf-8"))
    width = sum(f["length"] for f in fields)
    out = []
    for line in data.read_text(encoding="ascii").splitlines():
        if not line.strip():
            continue
        line = line.ljust(width)
        rec = {}
        for col, f in zip(columns, fields):
            if col is None:
                continue
            raw = line[f["offset"]: f["offset"] + f["length"]]
            rec[col] = raw.rstrip() if f["kind"] == "X" else int(raw) if f["scale"] == 0 and f["kind"] == "9" else decode(raw, f["scale"])
        out.append(rec)
    return out


def connect(db: str) -> sqlite3.Connection:
    con = sqlite3.connect(db)
    ddl = (ROOT / "migration" / "schema_postgres.sql").read_text()
    # SQLite has no exact NUMERIC type (it would store REAL): keep money as exact decimal text in the lab
    con.executescript(re.sub(r"NUMERIC\(\d+,\d+\)", "TEXT", ddl).replace("BIGINT", "INTEGER"))
    return con


def load(db: str, data: Path = ROOT / "legacy" / "data", cpy: Path = ROOT / "legacy" / "cpy") -> dict[str, int]:
    Path(db).parent.mkdir(parents=True, exist_ok=True)
    con = connect(db)
    counts = {}
    with con:
        for table, (fname, cname, cols) in TABLES.items():
            recs = rows(data / fname, cpy / cname, cols)
            con.execute(f"DELETE FROM {table}")
            names = [c for c in cols if c]
            con.executemany(f"INSERT INTO {table} ({', '.join(names)}) VALUES ({', '.join('?' for _ in names)})",
                            [[str(r[c]) if not isinstance(r[c], (int, str)) else r[c] for c in names] for r in recs])
            counts[table] = len(recs)
    con.close()
    return counts


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(ROOT / "out" / "cardops.db"))
    a = ap.parse_args()
    for t, n in load(a.db).items():
        print(f"loaded {n:>3} rows into {t}")
