"""The new claim-status service (JSON, its own database). Data comes from the CLM-1998 extract through migrate.load()."""
from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException

ROOT = Path(__file__).resolve().parents[1]


def load(db: sqlite3.Connection) -> int:
    """Migration: legacy extract -> new schema, translating status codes with config/status_codes.json."""
    codes = json.loads((ROOT / "config" / "status_codes.json").read_text(encoding="utf-8"))
    db.execute("CREATE TABLE IF NOT EXISTS claims (claim_no TEXT PRIMARY KEY, status TEXT, updated TEXT, stage TEXT, reserve_usd INTEGER)")
    n = 0
    for r in csv.DictReader((ROOT / "data" / "clm1998_extract.csv").open(encoding="utf-8")):
        u = r["last_update"]
        db.execute("INSERT OR REPLACE INTO claims VALUES (?,?,?,?,?)",
                   (r["claim_no"], codes[r["status_code"]], f"{u[:4]}-{u[4:6]}-{u[6:]}", r["stage"].title(), int(r["reserve_usd"])))
        n += 1
    db.commit()
    return n


def create_app() -> FastAPI:
    db = sqlite3.connect(":memory:", check_same_thread=False)
    load(db)
    app = FastAPI(title="Claim status service (new)")

    @app.get("/v1/claims/{claim_no}/status")
    def status(claim_no: str):
        row = db.execute("SELECT claim_no, status, updated, stage, reserve_usd FROM claims WHERE claim_no = ?", (claim_no,)).fetchone()
        if row is None:
            raise HTTPException(404, "claim not found")
        return dict(zip(["claim_no", "status", "updated", "stage", "reserve_usd"], row))

    return app


app = create_app()
