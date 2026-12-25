"""Field extraction behind one interface.

RuleExtractor reads the OCR text of the slice's sample claims with patterns: it runs anywhere, costs nothing and is the
fallback. In the engagement the LLM extractor (AI spec, claude-haiku-5-5 with escalation) implements the same
`extract(text) -> Extraction` interface; it needs a configured, contracted endpoint and is not called in this lab.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.normalize import normalize_amount, normalize_code, normalize_date

VERSION = "rule-extractor@1.1.0"
DOC = re.compile(r"^=== document: (\w+) page (\d+) ===$", re.M)
PATTERNS = {
    "policy_no": r"Policy No\.?:?\s*([A-Z]{2,3}-[A-Z]{3}-\d{4}-\d{6})",
    "member_id": r"Member ID:?\s*(M-\d{6}-\d{2})",
    "patient_name": r"Patient Name:?\s*(.+?)\s{2,}",
    "patient_dob": r"Birth Date:?\s*([0-9OoIl]{1,2}[/.-][0-9OoIl]{1,2}[/.-][0-9OoIl]{2,4})",
    "hospital_name": r"^([A-Z][A-Z .&]+(?:HOSPITAL|MEDICAL CENTER|CLINIC)[A-Z .]*\(SAMPLE\))",
    "billing_npi": r"NPI:?\s*(\d{10})\b",
    "patient_control_no": r"Patient Control No:?\s*([A-Z0-9-]+)",
    "admission_date": r"Admission Date:?\s*([0-9OoIl]{1,2}[/.-][0-9OoIl]{1,2}[/.-][0-9OoIl]{2,4})",
    "discharge_date": r"Discharge Date:?\s*([0-9OoIl]{1,2}[/.-][0-9OoIl]{1,2}[/.-][0-9OoIl]{2,4})",
    "total_charges": r"^Total Charges:?\s*(\$?\s*[0-9OoIl,]+(?:\.\d{2})?)",
    "non_covered_charges": r"Non-Covered Charges:?\s*(\$?\s*[0-9OoIl,]+(?:\.\d{2})?)",
    "pharmacy_bill_total": r"Pharmacy total:?\s*(\$?\s*[0-9OoIl,]+(?:\.\d{2})?)",
    "lab_total": r"Lab total:?\s*(\$?\s*[0-9OoIl,]+(?:\.\d{2})?)",
    "claimed_amount": r"Claimed Amount:?\s*(\$?\s*[0-9OoIl,]+(?:\.\d{2})?)",
    "tax_id": r"Federal Tax No\.?:?\s*(\d{2}-?\d{7})\b",
    "type_of_bill": r"Type of Bill:?\s*([0O]\d{3})\b",
}
OCR_FIX = str.maketrans({"O": "0", "o": "0", "I": "1", "l": "1"})
AMOUNTS = ("_amount", "_total", "_charges")


@dataclass
class Extraction:
    fields: dict
    documents: list = field(default_factory=list)
    extractor: str = VERSION


class RuleExtractor:
    def extract(self, text: str) -> Extraction:
        docs = [m.group(1) for m in DOC.finditer(text)]
        fields = {}
        for name, pat in PATTERNS.items():
            hits = re.findall(pat, text, re.M)
            if not hits:
                fields[name] = {"value": None, "confidence": 0.0}
                continue
            raw = hits[0].strip()
            conf = 0.95 if len(set(hits)) == 1 else 0.6                        # two different values: unsure
            if name.endswith(AMOUNTS) or name.endswith(("_date", "_dob")) or name == "type_of_bill":
                fixed = raw.translate(OCR_FIX)
                if fixed != raw and name != "type_of_bill":                     # type of bill (FL4) always starts with 0: safe
                    conf = min(conf, 0.6)                                       # OCR letter-for-digit repair: ask a person
                raw = fixed
            if name.endswith(AMOUNTS):
                val = normalize_amount(raw)
                value = f"{val:.2f}" if val is not None else None
            elif name.endswith(("_date", "_dob")):
                value = normalize_date(raw)
            elif name in ("type_of_bill", "billing_npi", "policy_no", "member_id", "patient_control_no", "tax_id"):
                value = normalize_code(raw)
            else:
                value = raw
            if value is None:
                conf = 0.0
            fields[name] = {"value": value, "confidence": conf}
        for opt in ("pharmacy_bill_total", "lab_total", "non_covered_charges"):
            if fields[opt]["value"] is None:
                fields[opt] = {"value": "0.00", "confidence": 0.95}                 # absent line = zero, by definition (DR-04)
        return Extraction(fields=fields, documents=docs)
