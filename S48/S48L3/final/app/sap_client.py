"""SAP client (OData V2) and the three-way match: invoice vs purchase order vs goods receipt."""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

import httpx

from .models import Invoice, Issue

S = "/sap/opu/odata/sap"


class SapError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(f"{status} {code}: {message}")
        self.status, self.code, self.message = status, code, message


def _odata_date(d) -> str:
    return f"/Date({int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp() * 1000)})/"


class SapClient:
    def __init__(self, http: httpx.Client):
        self.http = http   # base_url + auth set by the caller (mock, SAP sandbox or the client's system)

    def _get(self, path: str, **params) -> dict:
        r = self.http.get(S + path, params={"$format": "json", **params})
        if r.status_code == 404:
            return {}
        self._raise(r)
        return r.json()["d"]

    @staticmethod
    def _raise(r: httpx.Response) -> None:
        if r.status_code >= 400:
            try:
                e = r.json()["error"]
                raise SapError(r.status_code, e["code"], e["message"]["value"])
            except (ValueError, KeyError, TypeError):
                raise SapError(r.status_code, "HTTP", r.text[:200])

    def supplier_by_ein(self, ein: str) -> dict | None:
        res = self._get("/API_BUSINESS_PARTNER/A_Supplier", **{"$filter": f"TaxNumber2 eq '{ein}'"})["results"]
        return res[0] if res else None

    def purchase_order(self, po: str) -> dict | None:
        return self._get(f"/API_PURCHASEORDER_PROCESS_SRV/A_PurchaseOrder('{po}')", **{"$expand": "to_PurchaseOrderItem"}) or None

    def goods_receipts(self, po: str) -> list[dict]:
        return self._get("/API_MATERIAL_DOCUMENT_SRV/A_MaterialDocumentItem", **{"$filter": f"PurchaseOrder eq '{po}'"})["results"]

    def post_invoice(self, inv: Invoice, supplier: dict, po: dict, matched: list[tuple[str, Decimal, Decimal]]) -> dict:
        svc = S + "/API_SUPPLIERINVOICE_PROCESS_SRV"
        tok = self.http.get(svc + "/", headers={"x-csrf-token": "Fetch"}).headers.get("x-csrf-token")
        body = {"CompanyCode": po["CompanyCode"], "DocumentDate": _odata_date(inv.invoice_date), "PostingDate": _odata_date(inv.invoice_date),
                "SupplierInvoiceIDByInvcgParty": inv.invoice_id, "InvoicingParty": supplier["Supplier"], "DocumentCurrency": "USD",
                "InvoiceGrossAmount": str(inv.total), "TaxIsCalculatedAutomatically": True,
                "to_SuplrInvcItemPurOrdRef": {"results": [
                    {"SupplierInvoiceItem": str(n), "PurchaseOrder": po["PurchaseOrder"], "PurchaseOrderItem": item,
                     "DocumentCurrency": "USD", "SupplierInvoiceItemAmount": str(amount), "PurchaseOrderQuantityUnit": "EA",
                     "QuantityInPurchaseOrderUnit": str(qty), "TaxCode": "I1"} for n, (item, qty, amount) in enumerate(matched, 1)]}}
        r = self.http.post(svc + "/A_SupplierInvoice", json=body, headers={"x-csrf-token": tok or ""})
        self._raise(r)
        return r.json()["d"]


def three_way_match(inv: Invoice, supplier: dict | None, po: dict | None, grs: list[dict], price_tol: Decimal = Decimal("0.01")):
    """Returns (issues, matched lines [(po_item, qty, amount)])."""
    issues: list[Issue] = []
    if supplier is None:
        return [Issue(code="SUPPLIER_UNKNOWN", field="supplier_ein", message=f"no SAP supplier with EIN {inv.supplier_ein}")], []
    if supplier.get("PostingIsBlocked"):
        issues.append(Issue(code="SUPPLIER_BLOCKED", field="supplier_ein", message=f"supplier {supplier['Supplier']} is blocked for posting"))
    if po is None:
        return issues + [Issue(code="PO_NOT_FOUND", field="po_number", message=f"PO {inv.po_number} not found in SAP")], []
    if po["Supplier"] != supplier["Supplier"]:
        issues.append(Issue(code="PO_SUPPLIER_MISMATCH", field="po_number", message=f"PO {po['PurchaseOrder']} belongs to supplier {po['Supplier']}"))
    received = {g["PurchaseOrderItem"]: Decimal(g["QuantityInEntryUnit"]) for g in grs if g["GoodsMovementType"] == "101"}
    matched = []
    for line in inv.items:
        cand = next((p for p in po["to_PurchaseOrderItem"]["results"] if p["PurchaseOrderItemText"].lower() == line.description.lower()), None)
        if cand is None:
            issues.append(Issue(code="LINE_NOT_ON_PO", field="items", message=f"'{line.description}' is not on PO {po['PurchaseOrder']}"))
            continue
        price = Decimal(cand["NetPriceAmount"])
        if abs(line.unit_price - price) > price * price_tol:
            issues.append(Issue(code="PRICE_VARIANCE", field="items", message=f"'{line.description}': invoiced {line.unit_price}, PO price {price}"))
        if line.quantity > received.get(cand["PurchaseOrderItem"], Decimal(0)):
            issues.append(Issue(code="QTY_OVER_GR", field="items", message=f"'{line.description}': invoiced {line.quantity}, received {received.get(cand['PurchaseOrderItem'], 0)}"))
        matched.append((cand["PurchaseOrderItem"], line.quantity, line.amount))
    return issues, matched
