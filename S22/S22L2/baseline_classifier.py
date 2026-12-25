"""A local, non-LLM baseline: OCR with Tesseract, then rules. Cheap, private and explainable; the bar a vision model
has to beat. Needs the tesseract program (5.x recommended) and pytesseract."""
from __future__ import annotations

import re
from pathlib import Path

import pytesseract
from PIL import Image

from schemas import DocClassification

RULES = [("invoice", r"invoice|bill to|po number"), ("receipt", r"receipt|paid by|thank you"),
         ("shipping_label", r"ship to|parcel|weight"), ("screenshot", r"error \d+|close|connect")]
FIELDS = {"invoice_number": r"PM-INV-\d+", "total": r"Total USD\s+([\d,]+\.\d{2})", "order": r"SO-\d{4}", "error_code": r"Error (\d{3,4})",
          "date": r"\d\d/\d\d/20\d\d"}


def ocr(path: str | Path) -> tuple[str, float]:
    """Text and the mean word confidence (0-1) from Tesseract."""
    data = pytesseract.image_to_data(Image.open(path), output_type=pytesseract.Output.DICT)
    words = [(w, float(c)) for w, c in zip(data["text"], data["conf"]) if w.strip() and float(c) >= 0]
    text = pytesseract.image_to_string(Image.open(path), config="--psm 6")   # one block: keeps table rows on one line
    return text, (sum(c for _, c in words) / len(words) / 100) if words else 0.0


def classify(path: str | Path) -> DocClassification:
    text, conf = ocr(path)
    scores = {t: len(re.findall(p, text, re.I)) for t, p in RULES}
    best = max(scores, key=scores.get)
    doc_type = best if scores[best] else "other"
    fields = {}
    for name, pat in FIELDS.items():
        m = re.search(pat, text)
        if m:
            fields[name] = m.group(1) if m.groups() else m.group(0)
    return DocClassification(doc_type=doc_type, confidence=round(min(conf, 0.99), 2), key_fields=fields, readable=conf >= 0.80)
