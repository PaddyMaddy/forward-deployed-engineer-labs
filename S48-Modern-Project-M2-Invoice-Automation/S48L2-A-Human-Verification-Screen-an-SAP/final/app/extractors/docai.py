"""Azure Document Intelligence in Foundry Tools, prebuilt-invoice model, REST API v4.0 (api-version 2024-11-30).

analyze(): POST .../documentModels/prebuilt-invoice:analyze -> 202 + Operation-Location -> poll until "succeeded".
parse_analyze_result(): maps analyzeResult.documents[0].fields (InvoiceId, VendorTaxId, InvoiceTotal, Items ...) with
their confidence scores to our Extraction. The HTTP client is injectable (httpx.MockTransport in the tests).
"""
from __future__ import annotations

import base64
import json
import time
from decimal import Decimal
from pathlib import Path

import httpx

from ..models import Extraction, Field, LineItem

API_VERSION = "2024-11-30"
MAP = {"InvoiceId": "invoice_id", "InvoiceDate": "invoice_date", "VendorName": "supplier_name", "VendorTaxId": "supplier_ein",
       "CustomerName": "bill_to", "PurchaseOrder": "po_number", "SubTotal": "subtotal", "TotalTax": "tax", "InvoiceTotal": "total"}


def _value(f: dict) -> str | None:
    t = f.get("type")
    if t == "currency":
        return str(Decimal(str(f["valueCurrency"]["amount"])))
    if t == "date":
        return f.get("valueDate")
    if t == "number":
        return str(f.get("valueNumber"))
    return f.get("valueString", f.get("content"))


def parse_analyze_result(result: dict, file: str) -> Extraction:
    doc = result["analyzeResult"]["documents"][0]["fields"]
    fields = {ours: Field(value=_value(doc[theirs]), confidence=doc[theirs].get("confidence", 0.0), source="document-ai")
              if theirs in doc else Field(value=None, confidence=0.0, source="document-ai") for theirs, ours in MAP.items()}
    items = []
    for it in doc.get("Items", {}).get("valueArray", []):
        o = it["valueObject"]
        items.append(LineItem(description=o["Description"]["valueString"], quantity=Decimal(str(o["Quantity"]["valueNumber"])),
                              unit_price=Decimal(str(o["UnitPrice"]["valueCurrency"]["amount"])),
                              amount=Decimal(str(o["Amount"]["valueCurrency"]["amount"])),
                              confidence=min(o[k].get("confidence", 0) for k in ("Description", "Quantity", "UnitPrice", "Amount"))))
    return Extraction(file=file, method="document-ai", fields=fields, items=items)


class AzureDocumentIntelligence:
    def __init__(self, endpoint: str, key: str, http: httpx.Client | None = None, poll_seconds: float = 1.0):
        self.endpoint, self.key, self.poll = endpoint.rstrip("/"), key, poll_seconds
        self.http = http or httpx.Client(timeout=60)

    def analyze(self, pdf: bytes) -> dict:
        url = f"{self.endpoint}/documentintelligence/documentModels/prebuilt-invoice:analyze?api-version={API_VERSION}"
        r = self.http.post(url, headers={"Ocp-Apim-Subscription-Key": self.key},
                           json={"base64Source": base64.b64encode(pdf).decode()})
        r.raise_for_status()
        op = r.headers["Operation-Location"]
        for _ in range(120):
            s = self.http.get(op, headers={"Ocp-Apim-Subscription-Key": self.key}).json()
            if s["status"] == "succeeded":
                return s
            if s["status"] == "failed":
                raise RuntimeError(f"analyze failed: {s.get('error')}")
            time.sleep(self.poll)
        raise TimeoutError("analyze did not finish")

    def extract(self, path: str | Path) -> Extraction:
        return parse_analyze_result(self.analyze(Path(path).read_bytes()), Path(path).name)


class FixtureDocumentAI:
    """Offline lab stand-in: returns a saved analyze result (data/docai/<file>.analyze-result.json) for a scanned file."""

    def __init__(self, folder: str | Path):
        self.folder = Path(folder)

    def extract(self, path: str | Path) -> Extraction:
        p = self.folder / (Path(path).stem + ".analyze-result.json")
        return parse_analyze_result(json.loads(p.read_text(encoding="utf-8")), Path(path).name)
