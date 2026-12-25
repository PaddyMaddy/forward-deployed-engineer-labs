"""Text-layer extraction with layout: words with coordinates -> lines -> label/value pairs and the line-item table.
Returns None when the PDF has no text layer (a scan), so the pipeline can send it to Document AI instead."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from pathlib import Path

import pdfplumber

from ..models import Extraction, Field, LineItem

LABELS = {"Invoice No:": "invoice_id", "Invoice Date:": "invoice_date", "PO Number:": "po_number",
          "Bill To:": "bill_to", "EIN:": "supplier_ein"}
TOTALS = {"Subtotal": "subtotal", "Tax": "tax", "Total": "total"}
HIGH = 0.99


def money(s: str) -> Decimal | None:
    try:
        return Decimal(s.replace(",", ""))
    except InvalidOperation:
        return None


def lines(words: list[dict], tol: float = 3) -> list[list[dict]]:
    out: list[list[dict]] = []
    for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
        if out and abs(out[-1][0]["top"] - w["top"]) <= tol:
            out[-1].append(w)
        else:
            out.append([w])
    return [sorted(line, key=lambda w: w["x0"]) for line in out]


class PdfTextExtractor:
    def extract(self, path: str | Path) -> Extraction | None:
        with pdfplumber.open(str(path)) as pdf:
            words = [w for page in pdf.pages for w in page.extract_words(extra_attrs=["size"])]
        if not words:
            return None
        rows = lines(words)
        fields: dict[str, Field] = {}
        biggest = max(rows[:3], key=lambda r: r[0]["size"])
        fields["supplier_name"] = Field(value=" ".join(w["text"] for w in biggest), confidence=HIGH)
        header_i = next((i for i, r in enumerate(rows) if r[0]["text"] == "Description"), None)
        for r in rows:
            text = " ".join(w["text"] for w in r)
            for label, name in LABELS.items():
                if text.startswith(label) and name not in fields:
                    value = text[len(label):].strip()
                    fields[name] = Field(value=value or None, confidence=HIGH if value else 0.0)
                    break
            first = r[0]["text"]
            if first in TOTALS and len(r) >= 2 and money(r[-1]["text"]) is not None:
                fields[TOTALS[first]] = Field(value=str(money(r[-1]["text"])), confidence=HIGH)
        items: list[LineItem] = []
        if header_i is not None:
            cols = [w["x0"] for w in rows[header_i] if w["text"] in ("Description", "Qty", "Unit", "Amount")]
            for r in rows[header_i + 1:]:
                if r[0]["text"] in TOTALS:
                    break
                cells = ["", "", "", ""]
                for w in r:
                    c = max(i for i, x in enumerate(cols) if w["x0"] >= x - 2)
                    cells[c] = (cells[c] + " " + w["text"]).strip()
                q, p, a = money(cells[1]), money(cells[2]), money(cells[3])
                if None not in (q, p, a):
                    items.append(LineItem(description=cells[0], quantity=q, unit_price=p, amount=a))
        for name in ("invoice_id", "invoice_date", "po_number", "supplier_ein", "bill_to", "subtotal", "tax", "total"):
            fields.setdefault(name, Field(value=None, confidence=0.0))
        return Extraction(file=Path(path).name, method="pdf-text", fields=fields, items=items)
