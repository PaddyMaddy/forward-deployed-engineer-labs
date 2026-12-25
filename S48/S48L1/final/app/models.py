"""Extraction results and the validated invoice."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel


class Field(BaseModel):
    value: str | None = None
    confidence: float = 0.0          # 0..1; text-layer fields found by label get 0.99, missing ones 0.0
    source: str = "pdf-text"


class LineItem(BaseModel):
    description: str
    quantity: Decimal
    unit_price: Decimal
    amount: Decimal
    confidence: float = 0.99


class Extraction(BaseModel):
    file: str
    method: Literal["pdf-text", "document-ai"]
    fields: dict[str, Field]
    items: list[LineItem] = []


class Invoice(BaseModel):
    invoice_id: str
    invoice_date: date
    supplier_name: str
    supplier_ein: str
    bill_to: str
    po_number: str | None = None
    items: list[LineItem]
    subtotal: Decimal
    tax: Decimal
    total: Decimal


class Issue(BaseModel):
    code: str                          # e.g. TOTAL_MISMATCH, BAD_EIN, LOW_CONFIDENCE
    field: str | None = None
    message: str
    severity: Literal["error", "warning"] = "error"


class Result(BaseModel):
    extraction: Extraction
    invoice: Invoice | None
    issues: list[Issue]
    decision: Literal["auto", "review"]
    min_confidence: float
