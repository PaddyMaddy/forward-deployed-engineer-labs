"""The monolith (system of record at the start). Invoices live here with legacy names and codes.
Run: MONO_DB=mono.db uvicorn lab.monolith:app --port 8101"""
from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException

from lab.db import connect, outbox

DB = os.getenv("MONO_DB", "mono.db")
app = FastAPI(title="Monolith")
SEED = [("INV0091001", "0001000100", 1250000, 225000, "20261115", "O"), ("INV0091007", "0001000100", 1870050, 336609, "20261205", "O"),
        ("INV0090877", "0001000101", 2200000, 396000, "20260930", "D"), ("INV0090954", "0001000101", 1500000, 270000, "20261031", "P")]


def init(path: str = DB) -> None:
    with connect(path) as c:
        c.executescript("""DROP TABLE IF EXISTS invoices; DROP TABLE IF EXISTS outbox;
            CREATE TABLE invoices (INV_NO TEXT PRIMARY KEY, CUST_NO TEXT, INV_AMT_CTS INTEGER, TAX_CTS INTEGER, DUE_DT TEXT, STAT_CD TEXT);
            CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, entity TEXT, key TEXT, payload TEXT);""")
        c.executemany("INSERT INTO invoices VALUES (?, ?, ?, ?, ?, ?)", SEED)


def row(r) -> dict:
    return dict(r)


@app.get("/api/invoices")
def invoices(customer: str):
    with connect(DB) as c:
        rows = [row(r) for r in c.execute("SELECT * FROM invoices WHERE CUST_NO = ? ORDER BY INV_NO", (customer.zfill(10),))]
    return {"COUNT": len(rows), "ROWS": rows, "SOURCE": "monolith"}


@app.post("/api/invoices/{inv_no}/pay")
def pay(inv_no: str):
    with connect(DB) as c:
        if c.execute("UPDATE invoices SET STAT_CD = 'P' WHERE INV_NO = ? AND STAT_CD != 'P'", (inv_no,)).rowcount == 0:
            raise HTTPException(409, "INVOICE NOT OPEN OR NOT ON FILE")
        outbox(c, "invoice", inv_no, row(c.execute("SELECT * FROM invoices WHERE INV_NO = ?", (inv_no,)).fetchone()))
    return {"INV_NO": inv_no, "STAT_CD": "P", "SOURCE": "monolith"}


@app.post("/internal/apply")
def apply(change: dict):
    """Reverse sync target after cutover: keep the monolith's copy current for systems that still read it."""
    p = change["payload"]
    with connect(DB) as c:
        c.execute("INSERT OR REPLACE INTO invoices VALUES (:INV_NO, :CUST_NO, :INV_AMT_CTS, :TAX_CTS, :DUE_DT, :STAT_CD)", p)
    return {"applied": change["key"]}
