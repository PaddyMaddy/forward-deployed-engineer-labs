"""engine.py: the ClaimPilot business rules (TDD business rules) as plain, testable Python.

evaluate(claim, context) -> {"route": "deficiency" | "review" | "straight_through", "reasons": [...], "results": [...]}
claim:   {"fields": {name: {"value": str | None, "confidence": float}}, "documents": [doc types]}
context: {"policy": {...from PolicyAdmin...}, "existing_claims": [(member_id, admission_date, patient_control_no)],
          "received_on": "YYYY-MM-DD", "network_npis": optional set of in-network NPIs}
"""
from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from pathlib import Path

import yaml

RULES = yaml.safe_load((Path(__file__).parent / "business_rules.yaml").read_text(encoding="utf-8"))
CRITICAL = ["policy_no", "member_id", "patient_name", "admission_date", "discharge_date", "hospital_name", "billing_npi",
            "patient_control_no", "total_charges", "claimed_amount", "tax_id", "type_of_bill"]
TYPE_OF_BILL = re.compile(r"^0\d{2}[0-9A-Z]$")
EIN = re.compile(r"^\d{2}-\d{7}$")


def npi_check_digit(first9: str) -> str:
    """NPI check digit: Luhn formula over the prefix 80840 plus the first nine digits (CMS NPI standard)."""
    total = 0
    for i, ch in enumerate(reversed("80840" + first9)):
        d = int(ch) * (2 if i % 2 == 0 else 1)
        total += d - 9 if d > 9 else d
    return str((10 - total % 10) % 10)


def npi_valid(npi: str) -> bool:
    return bool(re.fullmatch(r"\d{10}", npi or "")) and npi_check_digit(npi[:9]) == npi[9]


def v(claim, name):
    return (claim["fields"].get(name) or {}).get("value")


def amount(claim, name):
    x = v(claim, name)
    return Decimal(x) if x not in (None, "") else Decimal("0")


def d(claim, name):
    x = v(claim, name)
    return date.fromisoformat(x) if x else None


def checks(claim, ctx):
    docs, pol = set(claim["documents"]), ctx.get("policy") or {}
    claimed = amount(claim, "claimed_amount")
    adm, dis = d(claim, "admission_date"), d(claim, "discharge_date")
    member = next((m for m in pol.get("members", []) if m["member_id"] == v(claim, "member_id")), None)
    allowed = amount(claim, "total_charges") - amount(claim, "non_covered_charges") + amount(claim, "pharmacy_bill_total") + amount(claim, "lab_total")
    npi = v(claim, "billing_npi") or ""
    network = ctx.get("network_npis")
    yield "BR-01", {"claim_form", "itemized_bill", "assignment_of_benefits"} <= docs and (claimed <= 100000 or "medical_records" in docs)
    yield "BR-02", "itemized_bill" in docs or "estimate_statement" not in docs
    yield "BR-03", bool(pol) and adm is not None and date.fromisoformat(pol["start"]) <= adm <= date.fromisoformat(pol["end"]) and pol.get("status") == "active"
    yield "BR-04", member is not None and member["dob"] == v(claim, "patient_dob")
    yield "BR-05", adm is not None and dis is not None and adm <= dis
    yield "BR-06", dis is not None and (date.fromisoformat(ctx["received_on"]) - dis).days <= 90
    yield "BR-07", claimed <= allowed
    yield "BR-08", not network or npi in network
    yield "BR-09", (v(claim, "member_id"), v(claim, "admission_date"), v(claim, "patient_control_no")) not in set(ctx.get("existing_claims", []))
    yield "BR-10", claimed <= 200000
    yield "BR-11", not (v(claim, "policy_no") or "").startswith("CMH-GRP") or bool(pol.get("rider_loaded"))
    yield "BR-12", all((claim["fields"].get(c) or {}).get("confidence", 0) >= 0.90 for c in CRITICAL)
    yield "BR-13", npi_valid(npi)
    yield "BR-14", bool(TYPE_OF_BILL.match(v(claim, "type_of_bill") or "")) and bool(EIN.match(v(claim, "tax_id") or ""))
    watch = ctx.get("watchlist") or {}
    yield "BR-16", npi not in watch.get("npis", set()) and (v(claim, "hospital_name") or "").upper() not in watch.get("names", set())


def evaluate(claim, ctx):
    results, reasons, routes = [], [], set()
    for rule_id, ok in checks(claim, ctx):
        meta = RULES["rules"][rule_id]
        result = "pass" if ok else meta["severity"]
        results.append({"rule_id": rule_id, "result": result, "rules_version": RULES["version"]})
        if not ok and meta["route"] != "none":
            routes.add(meta["route"])
            if meta["reason"] not in reasons:
                reasons.append(meta["reason"])
    route = "deficiency" if "deficiency" in routes else "review" if "review" in routes else "straight_through"
    return {"route": route, "reasons": reasons, "results": results}
