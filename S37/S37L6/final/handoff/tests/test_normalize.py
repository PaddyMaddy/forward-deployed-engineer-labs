"""Acceptance tests for task N-1 (given to the coding agent with CODING_AGENT_SPEC.md)."""
from decimal import Decimal

import pytest

from claimpilot.normalize import normalize, normalize_amount, normalize_code, normalize_date, normalize_text


@pytest.mark.parametrize("raw,expected", [
    ("$1,250.50", Decimal("1250.50")), ("USD 52,400", Decimal("52400.00")), ("52400.00", Decimal("52400.00")),
    ("$ 52,400", Decimal("52400.00")), ("(125.00)", Decimal("-125.00")), ("125,000.5", Decimal("125000.50")),
    ("twelve thousand", None), ("", None), (None, None)])
def test_amounts(raw, expected):
    assert normalize_amount(raw) == expected


@pytest.mark.parametrize("raw,expected", [
    ("03/05/2027", "2027-03-05"), ("3/5/27", "2027-03-05"), ("03-05-2027", "2027-03-05"), ("Mar 5, 2027", "2027-03-05"),
    ("March 5, 2027", "2027-03-05"), ("2027-03-05", "2027-03-05"), ("02/31/2027", None), ("next Tuesday", None)])
def test_dates_are_month_first(raw, expected):
    assert normalize_date(raw) == expected


def test_text_and_codes():
    assert normalize_text("  SUNRISE  Medical Center. ") == "sunrise medical center"
    assert normalize_code(" 0111 ") == "0111"


def test_dispatch_by_field_name():
    assert normalize("total_charges", "$52,400") == Decimal("52400.00")
    assert normalize("admission_date", "03/02/2027") == "2027-03-02"
    assert normalize("billing_npi", " 1234567893 ") == "1234567893"
