"""Mock of the finance payments interface (SAP side). Posting is SIMULATED in phase 1 (SOW); the shape follows a
journal-entry style request. Run: uvicorn integrations.mock_payments:app --port 8083"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Mock SAP payments (local)")
POSTED: dict[str, str] = {}
NEXT = {"doc": 1900000001}


class Payment(BaseModel):
    claim_id: str
    payee: str
    amount_usd: int
    company_code: str = "PM01"
    gl_account: str = "540100"          # claims paid - auto physical damage


@app.post("/sap/payments", status_code=201)
def post(p: Payment):
    if p.claim_id in POSTED:
        raise HTTPException(409, f"claim {p.claim_id} already paid with document {POSTED[p.claim_id]}")
    doc = str(NEXT["doc"])
    NEXT["doc"] += 1
    POSTED[p.claim_id] = doc
    return {"AccountingDocument": doc, "CompanyCode": p.company_code, "FiscalYear": "2026", "amount_usd": p.amount_usd}


def reset() -> None:
    POSTED.clear()
    NEXT["doc"] = 1900000001
