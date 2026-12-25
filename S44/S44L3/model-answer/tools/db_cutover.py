"""Database cutover rehearsal for the catalogue: freeze writes, copy, reconcile, switch, smoke test (with rollback).

    python tools/db_cutover.py --rehearse       # SQLite files stand in for SQL Server (source) and Azure SQL (target)
In production the copy is a bacpac (SqlPackage /Action:Export then Import) or Azure Database Migration Service;
the freeze, reconcile, switch and rollback steps are the same, and reconcile uses the same queries.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = {"CatalogBrand": ["Id", "Brand"], "CatalogType": ["Id", "Type"],
          "Catalog": ["Id", "Name", "Description", "Price", "CatalogBrandId", "CatalogTypeId", "AvailableStock"]}
DDL = """
CREATE TABLE CatalogBrand (Id INTEGER PRIMARY KEY, Brand TEXT NOT NULL);
CREATE TABLE CatalogType (Id INTEGER PRIMARY KEY, Type TEXT NOT NULL);
CREATE TABLE Catalog (Id INTEGER PRIMARY KEY, Name TEXT NOT NULL, Description TEXT, Price TEXT NOT NULL,
                      CatalogBrandId INTEGER NOT NULL REFERENCES CatalogBrand(Id), CatalogTypeId INTEGER NOT NULL REFERENCES CatalogType(Id),
                      AvailableStock INTEGER NOT NULL);
"""


def seed(db: Path) -> None:
    d = json.loads((ROOT / "data" / "catalog_seed.json").read_text())
    con = sqlite3.connect(db)
    con.executescript(DDL)
    con.executemany("INSERT INTO CatalogBrand VALUES (?, ?)", d["brands"])
    con.executemany("INSERT INTO CatalogType VALUES (?, ?)", d["types"])
    con.executemany("INSERT INTO Catalog VALUES (?, ?, ?, ?, ?, ?, ?)", d["items"])
    con.commit(); con.close()


def fingerprint(db: Path) -> dict:
    con = sqlite3.connect(db)
    out = {}
    for t, cols in TABLES.items():
        rows = con.execute(f"SELECT {', '.join(cols)} FROM {t} ORDER BY Id").fetchall()
        out[t] = {"rows": len(rows), "hash": hashlib.sha256(json.dumps(rows).encode()).hexdigest()[:16]}
    out["Catalog"]["sum_price"] = con.execute("SELECT printf('%.2f', SUM(CAST(Price AS REAL))) FROM Catalog").fetchone()[0]
    out["Catalog"]["sum_stock"] = con.execute("SELECT SUM(AvailableStock) FROM Catalog").fetchone()[0]
    out["Catalog"]["per_brand"] = dict(con.execute("""SELECT b.Brand, COUNT(c.Id) FROM CatalogBrand b
                                                      LEFT JOIN Catalog c ON c.CatalogBrandId = b.Id GROUP BY b.Id ORDER BY b.Id""").fetchall())
    con.close()
    return out


def copy(src: Path, dst: Path) -> None:
    s, d = sqlite3.connect(src), sqlite3.connect(dst)
    d.executescript(DDL)
    for t, cols in TABLES.items():
        d.executemany(f"INSERT INTO {t} ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})", s.execute(f"SELECT {', '.join(cols)} FROM {t}"))
    d.commit(); s.close(); d.close()


def rehearse(work: Path, break_copy: bool = False, break_price: bool = False) -> dict:
    work.mkdir(parents=True, exist_ok=True)
    src, dst, cfg, freeze = work / "source-sqlserver.db", work / "target-azuresql.db", work / "active-connection.json", work / "MAINTENANCE"
    for p in (src, dst, freeze):
        p.unlink(missing_ok=True)
    seed(src)
    cfg.write_text(json.dumps({"CatalogDb": "source"}))
    t0 = time.perf_counter()
    freeze.write_text("catalogue edits paused for the cutover")                       # 1 freeze writes (app shows read-only banner)
    print("1. writes frozen (MAINTENANCE flag)")
    copy(src, dst)                                                                       # 2 copy
    if break_copy:
        con = sqlite3.connect(dst); con.execute("DELETE FROM Catalog WHERE Id = 8"); con.commit(); con.close()
    if break_price:
        con = sqlite3.connect(dst); con.execute("UPDATE Catalog SET Price = '12.00' WHERE Id = 2"); con.commit(); con.close()
    print("2. data copied")
    a, b = fingerprint(src), fingerprint(dst)                                            # 3 reconcile
    same = a == b
    for t in TABLES:
        print(f"3. reconcile {t:<13} source {a[t]} target {b[t]} -> {'match' if a[t] == b[t] else 'MISMATCH'}")
    if not same:
        freeze.unlink()                                                                  # rollback: keep the source, unfreeze
        print("ROLLBACK: target does not match; application stays on the source database, writes unfrozen")
        return {"switched": False, "seconds": round(time.perf_counter() - t0, 3)}
    cfg.write_text(json.dumps({"CatalogDb": "target"}))                                  # 4 switch
    print("4. connection switched to the target")
    con = sqlite3.connect(dst)                                                           # 5 smoke test
    top = con.execute("SELECT c.Name, b.Brand FROM Catalog c JOIN CatalogBrand b ON b.Id = c.CatalogBrandId ORDER BY c.Id LIMIT 1").fetchone()
    con.close()
    print(f"5. smoke test: first item '{top[0]}' by {top[1]}")
    freeze.unlink()                                                                      # 6 unfreeze
    secs = round(time.perf_counter() - t0, 3)
    print(f"6. writes unfrozen; cutover window {secs} s (rehearsal); CUTOVER DONE")
    return {"switched": True, "seconds": secs}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rehearse", action="store_true")
    ap.add_argument("--break-copy", action="store_true", help="drop a row on purpose to see the rollback")
    ap.add_argument("--break-price", action="store_true", help="change one price on purpose: the row count still matches")
    a = ap.parse_args()
    raise SystemExit(0 if rehearse(ROOT / "out" / "cutover", a.break_copy, a.break_price)["switched"] else 1)   # a pipeline must see a rollback
