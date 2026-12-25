import pytest

from triage.rules import categorize


@pytest.mark.parametrize("text,expected", [
    ("VPN drops every 10 minutes", "network"),
    ("Locked out after MFA reset", "access"),
    ("Laptop battery is swelling", "hardware"),
    ("Payslip for October missing", "payroll"),
    ("Please order a new chair", "general"),
])
def test_categorize(text, expected):
    assert categorize(text) == expected
