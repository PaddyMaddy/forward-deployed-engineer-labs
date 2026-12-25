"""Mock SAP S/4HANA OData V2 services (local stand-in for the SAP sandbox / a client system). NOT SAP.

Shapes follow the public API definitions on the SAP Business Accelerator Hub:
  API_BUSINESS_PARTNER          A_Supplier                 (read: supplier by EIN; here in TaxNumber2: which TaxNumber field holds the EIN depends on the client's tax number category mapping)
  API_PURCHASEORDER_PROCESS_SRV A_PurchaseOrder + items    (read)
  API_MATERIAL_DOCUMENT_SRV     A_MaterialDocumentItem     (read: goods receipts, movement type 101)
  API_SUPPLIERINVOICE_PROCESS_SRV A_SupplierInvoice        (create, with the x-csrf-token handshake)
Run: uvicorn sap_mock.mock_sap:app --port 8082     Auth: basic SAP_USER / SAP_PASSWORD (default ap.bot / change-me-locally)
"""
from __future__ import annotations

import base64
import os
import secrets

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.responses import JSONResponse

USER, PASSWORD = os.getenv("SAP_USER", "ap.bot"), os.getenv("SAP_PASSWORD", "change-me-locally")
ROOT = "/sap/opu/odata/sap"
app = FastAPI(title="Mock SAP S/4HANA OData (local)")

SUPPLIERS = {
    "100045": {"Supplier": "100045", "SupplierName": "Summit Office Supplies (sample)", "TaxNumber2": "84-2718465", "PostingIsBlocked": False, "PurchasingIsBlocked": False},
    "100078": {"Supplier": "100078", "SupplierName": "Bluecrest IT Services (sample)", "TaxNumber2": "91-4820536", "PostingIsBlocked": False, "PurchasingIsBlocked": False},
}
POS = {
    "4500000123": {"PurchaseOrder": "4500000123", "Supplier": "100045", "CompanyCode": "PM01", "DocumentCurrency": "USD",
                   "items": [("10", "Letter copy paper, case of 10 reams", "50", "52.00"), ("20", "Whiteboard markers, box of 10", "12", "15.00")]},
    "4500000124": {"PurchaseOrder": "4500000124", "Supplier": "100045", "CompanyCode": "PM01", "DocumentCurrency": "USD",
                   "items": [("10", "Letter copy paper, case of 10 reams", "30", "52.00")]},
}
GOODS_RECEIPTS = {"4500000123": [("10", "40"), ("20", "12")], "4500000124": [("10", "30")]}
STATE = {"posted": {}, "next": 5105600101, "fail_next": 0}
TOKENS: set[str] = set()


def reset() -> None:
    STATE.update(posted={}, next=5105600101, fail_next=0)
    TOKENS.clear()
    for s in SUPPLIERS.values():
        s["PostingIsBlocked"] = False


def auth(authorization: str | None = Header(None)) -> str:
    try:
        user, _, pw = base64.b64decode((authorization or "")[6:]).decode().partition(":")
    except Exception:
        user, pw = "", ""
    if not (authorization or "").startswith("Basic ") or not (secrets.compare_digest(user, USER) and secrets.compare_digest(pw, PASSWORD)):
        raise HTTPException(401, "Unauthorized")
    return user


def odata_error(status: int, code: str, text: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": code, "message": {"lang": "en", "value": text}}})


def _filter_value(flt: str, field: str) -> str | None:
    pre = f"{field} eq '"
    return flt[len(pre):-1] if flt.startswith(pre) and flt.endswith("'") else None


@app.get(ROOT + "/API_BUSINESS_PARTNER/A_Supplier")
def suppliers(request: Request, _: str = Depends(auth)):
    ein = _filter_value(request.query_params.get("$filter", ""), "TaxNumber2")
    return {"d": {"results": [s for s in SUPPLIERS.values() if ein is None or s["TaxNumber2"] == ein]}}


@app.get(ROOT + "/API_PURCHASEORDER_PROCESS_SRV/A_PurchaseOrder('{po}')")
def purchase_order(po: str, _: str = Depends(auth)):
    p = POS.get(po)
    if not p:
        return odata_error(404, "/IWBEP/CM_MGW_RT/020", f"Resource not found for segment 'A_PurchaseOrderType' ({po})")
    items = [{"PurchaseOrder": po, "PurchaseOrderItem": i, "PurchaseOrderItemText": t, "OrderQuantity": q,
              "PurchaseOrderQuantityUnit": "EA", "NetPriceAmount": price, "DocumentCurrency": "USD"} for i, t, q, price in p["items"]]
    return {"d": {k: v for k, v in p.items() if k != "items"} | {"to_PurchaseOrderItem": {"results": items}}}


@app.get(ROOT + "/API_MATERIAL_DOCUMENT_SRV/A_MaterialDocumentItem")
def goods_receipts(request: Request, _: str = Depends(auth)):
    po = _filter_value(request.query_params.get("$filter", ""), "PurchaseOrder")
    rows = [{"PurchaseOrder": po, "PurchaseOrderItem": i, "QuantityInEntryUnit": q, "GoodsMovementType": "101"}
            for i, q in GOODS_RECEIPTS.get(po or "", [])]
    return {"d": {"results": rows}}


@app.get(ROOT + "/API_SUPPLIERINVOICE_PROCESS_SRV/")
def service_root(response: Response, x_csrf_token: str | None = Header(None), _: str = Depends(auth)):
    if (x_csrf_token or "").lower() == "fetch":
        tok = secrets.token_urlsafe(16)
        TOKENS.add(tok)
        response.headers["x-csrf-token"] = tok
    return {"d": {"EntitySets": ["A_SupplierInvoice"]}}


@app.post(ROOT + "/API_SUPPLIERINVOICE_PROCESS_SRV/A_SupplierInvoice", status_code=201)
async def create_invoice(request: Request, x_csrf_token: str | None = Header(None), _: str = Depends(auth)):
    if x_csrf_token not in TOKENS:
        return JSONResponse(status_code=403, content="CSRF token validation failed", headers={"x-csrf-token": "Required"})
    if STATE["fail_next"] > 0:
        STATE["fail_next"] -= 1
        return odata_error(503, "SY/530", "Service temporarily unavailable")
    body = await request.json()
    sup = SUPPLIERS.get(body.get("InvoicingParty", ""))
    if not sup:
        return odata_error(400, "M8/152", "Invoicing party does not exist")
    if sup["PostingIsBlocked"]:
        return odata_error(400, "M8/415", f"Supplier {sup['Supplier']} is blocked for posting")
    key = (body["InvoicingParty"], body["SupplierInvoiceIDByInvcgParty"])
    if key in STATE["posted"]:
        return odata_error(400, "M8/108", f"Check if invoice already entered under document number {STATE['posted'][key]}")
    doc = str(STATE["next"])
    STATE["next"] += 1
    STATE["posted"][key] = doc
    return {"d": {"SupplierInvoice": doc, "FiscalYear": "2026", "CompanyCode": body.get("CompanyCode"),
                  "SupplierInvoiceIDByInvcgParty": body["SupplierInvoiceIDByInvcgParty"], "InvoiceGrossAmount": body["InvoiceGrossAmount"],
                  "SupplierInvoiceStatus": "5"}}
