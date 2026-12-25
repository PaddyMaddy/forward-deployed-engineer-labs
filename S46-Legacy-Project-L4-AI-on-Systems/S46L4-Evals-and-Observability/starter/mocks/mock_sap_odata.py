"""Local mock of the SAP Business Accelerator Hub sandbox (OData v2, read-only), for the two APIs this project uses:
API_SALES_ORDER_SRV (A_SalesOrder) and API_BUSINESS_PARTNER (A_BusinessPartner).

The real sandbox (https://sandbox.api.sap.com/s4hanacloud) needs your own API key in the APIKey header and is read-only.
This mock keeps the same URL paths, the {"d": ...} response shape, $top/$skip/$filter (eq, and)/$select, the APIKey
check and the read-only behaviour, with sample data. It is NOT SAP: no authorizations, no business logic.

Run:  uvicorn mocks.mock_sap_odata:app --port 9972
"""
from __future__ import annotations

import re

from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="Mock SAP OData sandbox (local, read-only)")
SO = "/sap/opu/odata/sap/API_SALES_ORDER_SRV"
BP = "/sap/opu/odata/sap/API_BUSINESS_PARTNER"

PARTNERS = {
    "1000123": {"BusinessPartner": "1000123", "BusinessPartnerFullName": "Acme Retail (sample)", "BusinessPartnerCategory": "2", "BusinessPartnerIsBlocked": False},
    "1000456": {"BusinessPartner": "1000456", "BusinessPartnerFullName": "Nordic Parts (sample)", "BusinessPartnerCategory": "2", "BusinessPartnerIsBlocked": False},
}
ORDERS = {
    "5001": {"SalesOrder": "5001", "SalesOrderType": "OR", "SoldToParty": "1000123", "CreationDate": "/Date(1794873600000)/",
             "RequestedDeliveryDate": "/Date(1795478400000)/", "PurchaseOrderByCustomer": "ACME-PO-7781", "TotalNetAmount": "18450.00",
             "TransactionCurrency": "USD", "OverallSDProcessStatus": "A", "OverallTotalDeliveryStatus": "A", "DeliveryBlockReason": "01", "HeaderBillingBlockReason": ""},
    "5002": {"SalesOrder": "5002", "SalesOrderType": "OR", "SoldToParty": "1000123", "CreationDate": "/Date(1793491200000)/",
             "RequestedDeliveryDate": "/Date(1794096000000)/", "PurchaseOrderByCustomer": "ACME-PO-7702", "TotalNetAmount": "920.00",
             "TransactionCurrency": "USD", "OverallSDProcessStatus": "C", "OverallTotalDeliveryStatus": "C", "DeliveryBlockReason": "", "HeaderBillingBlockReason": ""},
    "5003": {"SalesOrder": "5003", "SalesOrderType": "OR", "SoldToParty": "1000456", "CreationDate": "/Date(1795046400000)/",
             "RequestedDeliveryDate": "/Date(1796083200000)/", "PurchaseOrderByCustomer": "NP-4410", "TotalNetAmount": "7300.00",
             "TransactionCurrency": "EUR", "OverallSDProcessStatus": "B", "OverallTotalDeliveryStatus": "B", "DeliveryBlockReason": "", "HeaderBillingBlockReason": ""},
}


def error(status: int, code: str, text: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": {"lang": "en", "value": text}}})


def filtered(rows: list[dict], flt: str | None) -> list[dict]:
    for k, v in re.findall(r"(\w+) eq '([^']*)'", flt or ""):
        rows = [r for r in rows if str(r.get(k)) == v]
    return rows


def select(row: dict, sel: str | None, entity: str, key: str) -> dict:
    out = {k: v for k, v in row.items() if not sel or k in sel.split(",")}
    return {"__metadata": {"type": entity, "uri": f"{key}"}, **out}


@app.middleware("http")
async def sandbox_rules(request: Request, call_next):
    if not request.headers.get("APIKey"):
        return error(401, "401", "Missing API key: add the APIKey header from your SAP Business Accelerator Hub account")
    if request.method not in ("GET", "HEAD"):
        return error(405, "405", "The sandbox system is read-only: write operations are not allowed")
    return await call_next(request)


@app.get(SO + "/A_SalesOrder")
def list_orders(top: int = 50, skip: int = 0, flt: str | None = None, sel: str | None = None, request: Request = None):
    q = request.query_params
    top, skip, flt, sel = int(q.get("$top", top)), int(q.get("$skip", skip)), q.get("$filter"), q.get("$select")
    rows = filtered(list(ORDERS.values()), flt)[skip: skip + top]
    return {"d": {"results": [select(r, sel, "API_SALES_ORDER_SRV.A_SalesOrderType", f"A_SalesOrder('{r['SalesOrder']}')") for r in rows]}}


@app.get(SO + "/A_SalesOrder('{order}')")
def get_order(order: str, request: Request):
    if order not in ORDERS:
        return error(404, "SY/530", f"Resource not found for segment 'A_SalesOrderType' with key '{order}'")
    return {"d": select(ORDERS[order], request.query_params.get("$select"), "API_SALES_ORDER_SRV.A_SalesOrderType", f"A_SalesOrder('{order}')")}


@app.get(BP + "/A_BusinessPartner('{bp}')")
def get_partner(bp: str, request: Request):
    if bp not in PARTNERS:
        return error(404, "SY/530", f"Resource not found for segment 'A_BusinessPartnerType' with key '{bp}'")
    return {"d": select(PARTNERS[bp], request.query_params.get("$select"), "API_BUSINESS_PARTNER.A_BusinessPartnerType", f"A_BusinessPartner('{bp}')")}
