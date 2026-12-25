"""Business validation and routing: every rule adds an Issue; any error or a low-confidence key field -> human review."""
from __future__ import annotations

import json
import re
from datetime import date
from decimal import Decimal
from pathlib import Path

from pydantic import ValidationError

from .models import Extraction, Invoice, Issue, Result

CONFIG = json.loads((Path(__file__).resolve().parents[1] / "config" / "rules.json").read_text(encoding="utf-8"))
EIN_RE = re.compile(r"^[0-9]{2}-[0-9]{7}$")
# Prefixes the IRS assigns (IRS: "How EINs are assigned and valid EIN prefixes"); review this list once a year.
EIN_PREFIXES = {f"{n:02d}" for n in (*range(1, 7), *range(10, 17), *range(20, 28), *range(30, 49), *range(50, 69), *range(71, 78),
                                     *range(80, 89), *range(90, 96), 98, 99)}


def ein_ok(e: str) -> bool:
    """Format NN-NNNNNNN plus a prefix the IRS actually assigns (an EIN has no check digit)."""
    return bool(e) and bool(EIN_RE.match(e)) and e[:2] in EIN_PREFIXES


def validate(ex: Extraction, today: date | None = None) -> Result:
    today = today or date.today()
    issues: list[Issue] = []
    fv = {k: f.value for k, f in ex.fields.items()}
    for name in CONFIG["required_fields"]:
        if not fv.get(name):
            issues.append(Issue(code="MISSING_FIELD", field=name, message=f"{name} not found on the document"))
    if not fv.get("po_number"):
        issues.append(Issue(code="NO_PO", field="po_number", message="No purchase order: needs a cost-center approver", severity="warning"))
    inv = None
    try:
        inv = Invoice(**{k: v for k, v in fv.items() if v is not None}, items=ex.items)
    except ValidationError as e:
        for err in e.errors():
            if err["type"] != "missing":
                issues.append(Issue(code="BAD_VALUE", field=str(err["loc"][0]), message=err["msg"]))
    if inv:
        tol = Decimal(str(CONFIG["rounding_tolerance"]))
        if not ein_ok(inv.supplier_ein):
            issues.append(Issue(code="BAD_EIN", field="supplier_ein", message=f"{inv.supplier_ein} is not a valid EIN"))
        if not inv.bill_to.startswith(CONFIG["our_name"]):
            issues.append(Issue(code="WRONG_BUYER", field="bill_to", message="Invoice is not addressed to PaddyMaddy"))
        for i, it in enumerate(inv.items, 1):
            if abs(it.quantity * it.unit_price - it.amount) > tol:
                issues.append(Issue(code="LINE_MATH", field=f"items[{i}]", message=f"line {i}: {it.quantity} x {it.unit_price} != {it.amount}"))
        if not inv.items:
            issues.append(Issue(code="NO_LINES", field="items", message="no line items found"))
        elif abs(sum(i.amount for i in inv.items) - inv.subtotal) > tol:
            issues.append(Issue(code="SUBTOTAL_MISMATCH", field="subtotal", message=f"lines add up to {sum(i.amount for i in inv.items)}, subtotal says {inv.subtotal}"))
        if abs(inv.subtotal + inv.tax - inv.total) > tol:
            issues.append(Issue(code="TOTAL_MISMATCH", field="total", message=f"{inv.subtotal} + {inv.tax} = {inv.subtotal + inv.tax}, total says {inv.total}"))
        if inv.subtotal and not any(abs(inv.tax / inv.subtotal - Decimal(str(r))) < Decimal("0.0005") for r in CONFIG["sales_tax_rates"]):
            issues.append(Issue(code="TAX_RATE", field="tax", message=f"tax is {inv.tax / inv.subtotal:.2%} of subtotal, not an expected sales tax rate"))
        if inv.invoice_date > today:
            issues.append(Issue(code="FUTURE_DATE", field="invoice_date", message="invoice date is in the future"))
    thr = CONFIG["confidence_threshold"]
    key = {k: ex.fields[k].confidence for k in CONFIG["key_fields"] if k in ex.fields and ex.fields[k].value}
    low = {k: c for k, c in key.items() if c < thr}
    for k, c in low.items():
        issues.append(Issue(code="LOW_CONFIDENCE", field=k, message=f"{k} read with confidence {c:.2f} (< {thr})", severity="warning"))
    min_conf = min([*key.values(), *(i.confidence for i in ex.items)], default=0.0)
    decision = "auto" if not issues else "review"
    return Result(extraction=ex, invoice=inv, issues=issues, decision=decision, min_confidence=round(min_conf, 3))
