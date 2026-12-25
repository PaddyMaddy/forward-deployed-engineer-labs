"""The new Invoices service: owns invoices, reads customers from the monolith through the ACL.
It answers on the SAME public path as the monolith (/api/invoices), in the legacy response shape, so clients do not
change while traffic moves (the clean model is internal; /v2/invoices exposes it for new clients).
Run: LEGACY_URL=http://127.0.0.1:8101 uvicorn invoice_service:app --port 8102"""
from __future__ import annotations

import os

from fastapi import FastAPI

from acl import Invoice, LegacyCustomers, to_invoice
from legacy_monolith import INVOICES as SEED          # initial load; in real life a migration / CDC copy

app = FastAPI(title="PaddyMaddy invoice service")
HIDE_PAID = os.getenv("HIDE_PAID") == "1"   # release 1.0.0 hid paid invoices by mistake (kept to practise the parallel run)
STORE: list[Invoice] = [to_invoice(r) for r in SEED]
customers = LegacyCustomers(os.getenv("LEGACY_URL", "http://127.0.0.1:8101"))


def to_legacy_shape(inv: Invoice) -> dict:
    code = {v: k for k, v in {"O": "open", "P": "paid", "D": "disputed"}.items()}[inv.status]
    return {"INV_NO": inv.number, "CUST_NO": inv.customer_id.zfill(10), "INV_AMT_CTS": int(inv.net * 100),
            "TAX_CTS": int(inv.tax * 100), "DUE_DT": inv.due.strftime("%Y%m%d"), "STAT_CD": code}


@app.get("/api/invoices")
def invoices(customer: str):
    rows = [to_legacy_shape(i) for i in STORE if i.customer_id == customer and not (HIDE_PAID and i.status == "paid")]
    return {"COUNT": len(rows), "ROWS": rows, "SOURCE": "invoice-service"}


@app.get("/v2/customers/{customer_id}/invoices")
def invoices_v2(customer_id: str):
    c = customers.get(customer_id)
    return {"customer": c and {"id": c.id, "name": c.name, "status": c.status},
            "invoices": [i.to_json() for i in STORE if i.customer_id == customer_id]}


@app.get("/api/health")
def health():
    return {"status": "UP", "system": "invoice-service"}
