import pytest

from triage.routing import Route, route


@pytest.mark.req("REQ-1")
@pytest.mark.parametrize("text,group", [
    ("VPN drops every 10 minutes", "Network Operations"),
    ("Locked out after MFA reset", "Identity and Access"),
    ("Laptop keyboard broken", "End-User Computing"),
    ("Payroll export failed", "HR Systems"),
    ("Please order a new chair", "Service Desk"),
])
def test_groups(text, group):
    assert route(text).group == group


@pytest.mark.req("REQ-2")
def test_p1_notifies_major_incident_manager():
    assert route("Email outage for all of Finance", 140).notify == ("Major Incident Manager",)
    assert route("Email outage for all of Finance", 3).notify == ()


@pytest.mark.req("REQ-3")
@pytest.mark.parametrize("text,confidential", [
    ("Salary not credited this month", True),
    ("Payslip shows the wrong bank", True),
    ("Payroll export failed", False),
])
def test_confidential_payroll(text, confidential):
    assert route(text).confidential is confidential


@pytest.mark.req("REQ-4")
def test_returns_a_frozen_route():
    r = route("Laptop battery swelling")
    assert r == Route("End-User Computing", ("Major Incident Manager",), False)
    with pytest.raises(AttributeError):
        r.group = "x"
