"""The new invoice service with its own database and its own model; answers in the legacy shape on /api/invoices
(clients do not change). Changes it makes go to its own outbox (for the reverse sync after cutover).
Run: NEW_DB=new.db uvicorn lab.invoice_service:app --port 8102"""
from __future__ import annotations

import os
from datetime import datetime
from decimal import Decimal

from fastapi import FastAPI, HTTPException

from lab.db import connect, outbox

DB = os.getenv("NEW_DB", "new.db")
app = FastAPI(title="Invoice service")
TO_CODE = {"open": "O", "paid": "P", "disputed": "D"}
FROM_CODE = {v: k for k, v in TO_CODE.items()}


def init(path: str = DB) -> None:
    with connect(path) as c:
        c.executescript("""DROP TABLE IF EXISTS invoice; DROP TABLE IF EXISTS outbox;
            CREATE TABLE invoice (number TEXT PRIMARY KEY, customer_id TEXT, net TEXT, tax TEXT, due TEXT, status TEXT);
            CREATE TABLE outbox (id INTEGER PRIMARY KEY AUTOINCREMENT, entity TEXT, key TEXT, payload TEXT);""")


def from_legacy(p: dict) -> tuple:
    return (p["INV_NO"], p["CUST_NO"].lstrip("0"), str(Decimal(p["INV_AMT_CTS"]) / 100), str(Decimal(p["TAX_CTS"]) / 100),
            datetime.strptime(p["DUE_DT"], "%Y%m%d").date().isoformat(), FROM_CODE[p["STAT_CD"]])


def to_legacy(r) -> dict:
    return {"INV_NO": r["number"], "CUST_NO": r["customer_id"].zfill(10), "INV_AMT_CTS": int(Decimal(r["net"]) * 100),
            "TAX_CTS": int(Decimal(r["tax"]) * 100), "DUE_DT": r["due"].replace("-", ""), "STAT_CD": TO_CODE[r["status"]]}


@app.get("/api/invoices")
def invoices(customer: str):
    with connect(DB) as c:
        rows = [to_legacy(r) for r in c.execute("SELECT * FROM invoice WHERE customer_id = ? ORDER BY number", (customer.lstrip("0"),))]
    return {"COUNT": len(rows), "ROWS": rows, "SOURCE": "invoice-service"}


@app.post("/api/invoices/{number}/pay")
def pay(number: str):
    with connect(DB) as c:
        if c.execute("UPDATE invoice SET status = 'paid' WHERE number = ? AND status != 'paid'", (number,)).rowcount == 0:
            raise HTTPException(409, "INVOICE NOT OPEN OR NOT ON FILE")
        outbox(c, "invoice", number, to_legacy(c.execute("SELECT * FROM invoice WHERE number = ?", (number,)).fetchone()))
    return {"INV_NO": number, "STAT_CD": "P", "SOURCE": "invoice-service"}


@app.post("/internal/apply")
def apply(change: dict):
    """Forward sync target while the monolith is the system of record (idempotent upsert)."""
    with connect(DB) as c:
        c.execute("INSERT OR REPLACE INTO invoice VALUES (?, ?, ?, ?, ?, ?)", from_legacy(change["payload"]))
    return {"applied": change["key"]}
