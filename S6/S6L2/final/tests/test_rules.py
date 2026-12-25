import pytest

from triage.rules import Triage, categorize, prioritize, triage


@pytest.mark.parametrize("text,expected", [
    ("VPN drops every 10 minutes", "network"),
    ("Locked out after MFA reset", "access"),
    ("Laptop battery is swelling", "hardware"),
    ("Payslip for October missing", "payroll"),
    ("Please order a new chair", "general"),
])
def test_categorize(text, expected):
    assert categorize(text) == expected


@pytest.mark.parametrize("text,users,expected", [
    ("Laptop battery is swelling", 1, "P1"),            # safety always P1
    ("Payroll system down", 120, "P1"),                 # urgent + wide impact
    ("Payroll system down", 3, "P2"),                   # urgent only
    ("Slow file share", 80, "P2"),                      # wide impact only
    ("Locked out after MFA reset", 1, "P3"),            # access
    ("Payslip for October missing", 1, "P3"),           # payroll
    ("Slow file share", 49, "P4"),                      # one user below wide impact
    ("Please order a new chair", 1, "P4"),
])
def test_prioritize(text, users, expected):
    assert prioritize(text, users) == expected


def test_triage_returns_both_fields():
    assert triage("VPN outage for the whole office", 200) == Triage("network", "P1")


def test_rejects_zero_users():
    with pytest.raises(ValueError):
        prioritize("anything", 0)
