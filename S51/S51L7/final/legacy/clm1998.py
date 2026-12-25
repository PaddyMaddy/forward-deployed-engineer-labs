"""Stand-in for the legacy claims system CLM-1998: a read-only, fixed-width text status interface (it cannot be changed).
Record layout: claim no (14) | status code (2) | last update YYYYMMDD (8) | stage (20) | reserve USD (9, zero-padded)."""
from __future__ import annotations

import csv
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

DATA = Path(__file__).resolve().parents[1] / "data" / "clm1998_extract.csv"
app = FastAPI(title="CLM-1998 status (legacy stand-in)")
ROWS = {r["claim_no"]: r for r in csv.DictReader(DATA.open(encoding="utf-8"))}


@app.get("/clm/status", response_class=PlainTextResponse)
def status(claim: str):
    r = ROWS.get(claim)
    if r is None:
        return PlainTextResponse("E404 CLAIM NOT FOUND", status_code=404)
    return f"{r['claim_no']:<14}{r['status_code']:>2}{r['last_update']:>8}{r['stage']:<20}{int(r['reserve_usd']):09d}"
