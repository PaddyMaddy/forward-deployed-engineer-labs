"""The legacy monolith (stand-in): customers and invoices in one app, legacy field names and codes.
Run: uvicorn legacy_monolith:app --port 8101"""
from fastapi import FastAPI, HTTPException

app = FastAPI(title="PaddyMaddy legacy monolith")
CUSTOMERS = {"1000100": {"CUST_NO": "0001000100", "CUST_NM": "PADDYMADDY RETAIL (SAMPLE)", "STAT_CD": "A", "CR_LMT_CTS": 5000000},
             "1000101": {"CUST_NO": "0001000101", "CUST_NM": "ACME RETAIL (SAMPLE)", "STAT_CD": "S", "CR_LMT_CTS": 4000000}}
INVOICES = [
    {"INV_NO": "INV0091001", "CUST_NO": "0001000100", "INV_AMT_CTS": 1250000, "TAX_CTS": 225000, "DUE_DT": "20261115", "STAT_CD": "O"},
    {"INV_NO": "INV0091007", "CUST_NO": "0001000100", "INV_AMT_CTS": 1870050, "TAX_CTS": 336609, "DUE_DT": "20261205", "STAT_CD": "O"},
    {"INV_NO": "INV0090877", "CUST_NO": "0001000101", "INV_AMT_CTS": 2200000, "TAX_CTS": 396000, "DUE_DT": "20260930", "STAT_CD": "D"},
    {"INV_NO": "INV0090954", "CUST_NO": "0001000101", "INV_AMT_CTS": 1500000, "TAX_CTS": 270000, "DUE_DT": "20261031", "STAT_CD": "P"},
]


@app.get("/api/customers/{cust_id}")
def customer(cust_id: str):
    if cust_id not in CUSTOMERS:
        raise HTTPException(404, "CUSTOMER NOT ON FILE")
    return CUSTOMERS[cust_id]


@app.get("/api/invoices")
def invoices(customer: str):
    rows = [i for i in INVOICES if i["CUST_NO"].lstrip("0") == customer]
    return {"COUNT": len(rows), "ROWS": rows, "SOURCE": "monolith"}


@app.get("/api/health")
def health():
    return {"status": "UP", "system": "monolith"}
