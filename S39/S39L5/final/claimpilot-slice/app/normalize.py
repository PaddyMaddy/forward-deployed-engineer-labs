"""app/normalize.py (the same reviewed code as claimpilot/normalize.py from the AI spec lecture): normalize extracted values before comparing or validating them.

Written by a coding agent from CODING_AGENT_SPEC.md (task N-1) and reviewed by Paddy; acceptance tests in
handoff/tests/test_normalize.py.
"""
from __future__ import annotations

import re
from datetime import date
from decimal import Decimal, InvalidOperation

MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
_CURRENCY = re.compile(r"(?i)(\$|\busd\b)")


def normalize_amount(text: str | None) -> Decimal | None:
    """'$1,250.50' -> Decimal('1250.50'); 'USD 52,400' -> 52400.00; '(125.00)' -> -125.00; None when it is not an amount."""
    if text is None:
        return None
    s = _CURRENCY.sub("", str(text)).strip()
    negative = s.startswith("(") and s.endswith(")")
    s = s.strip("()").replace(",", "").replace(" ", "")
    if not re.fullmatch(r"\d+(\.\d+)?", s):
        return None
    try:
        value = Decimal(s).quantize(Decimal("0.01"))
    except InvalidOperation:
        return None
    return -value if negative else value


def normalize_date(text: str | None) -> str | None:
    """Month-first (US) dates to ISO: '03/05/2027', '3/5/27', '03-05-2027', 'Mar 5, 2027', 'March 5, 2027', '2027-03-05' -> '2027-03-05'."""
    if not text:
        return None
    s = str(text).strip().lower()
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        y, mo, d = map(int, m.groups())
    elif m := re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{2}|\d{4})", s):
        mo, d, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        y += 2000 if len(m.group(3)) == 2 else 0
    elif m := re.fullmatch(r"([a-z]{3,9})\.? (\d{1,2}),? (\d{4})", s):
        mo, d, y = MONTHS.get(m.group(1)[:3]), int(m.group(2)), int(m.group(3))
    else:
        return None
    try:
        return date(y, mo, d).isoformat()
    except (TypeError, ValueError):
        return None


def normalize_text(text: str | None) -> str | None:
    """Case-fold, collapse spaces, strip surrounding punctuation: '  SUNRISE  Medical Center. ' -> 'sunrise medical center'."""
    if text is None:
        return None
    return re.sub(r"\s+", " ", str(text)).strip(" .,;:-").casefold() or None


def normalize_code(text: str | None) -> str | None:
    """NPI, type of bill, tax ID, policy numbers: upper case, no spaces."""
    return re.sub(r"\s+", "", str(text)).upper() or None if text is not None else None


def normalize(field: str, value: str | None):
    if field.endswith(("_amount", "_total", "_charges")):
        return normalize_amount(value)
    if field.endswith(("_date", "_dob")):
        return normalize_date(value)
    if field in ("type_of_bill", "billing_npi", "policy_no", "member_id", "patient_control_no", "tax_id"):
        return normalize_code(value)
    return normalize_text(value)
