"""Catalogue data access for the assistant (read-only). Lab: SQLite seeded with the sample catalogue (same table and
column names as the app's database); production: a read-only login on Azure SQL."""
from __future__ import annotations

import json
import os
import sqlite3
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def connect() -> sqlite3.Connection:
    db = os.getenv("CATALOG_DB")
    if db:
        return sqlite3.connect(db)
    con = sqlite3.connect(":memory:")
    d = json.loads((ROOT / "data" / "catalog_seed.json").read_text())
    con.executescript("""CREATE TABLE CatalogBrand (Id INTEGER PRIMARY KEY, Brand TEXT); CREATE TABLE CatalogType (Id INTEGER PRIMARY KEY, Type TEXT);
                         CREATE TABLE Catalog (Id INTEGER PRIMARY KEY, Name TEXT, Description TEXT, Price TEXT, CatalogBrandId INTEGER,
                                               CatalogTypeId INTEGER, AvailableStock INTEGER);""")
    con.executemany("INSERT INTO CatalogBrand VALUES (?, ?)", d["brands"])
    con.executemany("INSERT INTO CatalogType VALUES (?, ?)", d["types"])
    con.executemany("INSERT INTO Catalog VALUES (?, ?, ?, ?, ?, ?, ?)", d["items"])
    return con


def items(con: sqlite3.Connection) -> list[dict]:
    rows = con.execute("""SELECT c.Id, c.Name, c.Description, c.Price, b.Brand, t.Type, c.AvailableStock FROM Catalog c
                          JOIN CatalogBrand b ON b.Id = c.CatalogBrandId JOIN CatalogType t ON t.Id = c.CatalogTypeId ORDER BY c.Id""").fetchall()
    return [{"id": r[0], "name": r[1], "description": r[2], "price": Decimal(r[3]), "brand": r[4], "type": r[5], "stock": r[6]} for r in rows]
