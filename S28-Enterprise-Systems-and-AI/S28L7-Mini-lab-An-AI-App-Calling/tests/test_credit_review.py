"""The whole workflow against the four local systems (in-process), plus the credit policy on its own."""
import threading
from datetime import date
from decimal import Decimal
from wsgiref.simple_server import make_server

import pytest
from fastapi.testclient import TestClient
from zeep import Client as Zeep

import credit_review_agent as agent
import mock_salesforce
import mock_sap_odata
import mock_servicenow
import soap_server
from clients.salesforce_client import SalesforceClient
from clients.sap_client import SapODataClient
from clients.servicenow_client import ServiceNowClient
from mapping.legacy_mapper import Customer, Invoice


@pytest.fixture(scope="module")
def wsdl():
    srv = make_server("127.0.0.1", 0, soap_server.app, handler_class=soap_server.QuietHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}/ar?wsdl"
    srv.shutdown()


@pytest.fixture
def systems(wsdl, monkeypatch):
    monkeypatch.delenv("LLM_BASE_URL", raising=False)
    mock_servicenow.reset()
    mock_salesforce.reset()
    return agent.Systems(SapODataClient("http://sap/s4hanacloud/sap/opu/odata/sap", "k", TestClient(mock_sap_odata.app)),
                         SalesforceClient("http://sf", "paddymaddy-local-client", "change-me-locally", TestClient(mock_salesforce.app)),
                         ServiceNowClient("http://sn", "paddy.admin", "change-me-locally", TestClient(mock_servicenow.app)), Zeep(wsdl))


def test_dry_run_writes_nothing(systems):
    plans = agent.review(systems, apply=False)
    assert [(p["order"], p["decision"]) for p in plans] == [("4000002", "hold"), ("4000004", "recommend-release")]
    assert len(mock_servicenow.DB["incident"]) == 5 and len(mock_salesforce.DB["Case"]) == 2


def test_apply_creates_once_then_skips(systems):
    first = agent.review(systems, apply=True)
    assert first[0]["result"].startswith("created INC0010106 and Case 500")
    again = agent.review(systems, apply=True)
    assert again[0]["result"] == "skipped: INC0010106 already exists for SO-4000002"
    assert len(mock_salesforce.DB["Case"]) == 4
    assert [a["step"] for a in systems.audit[:3]] == ["sap.read", "legacy.read", "write"]


def cust(**kw):
    base = dict(customer_id="1", sap_business_partner="1", name="T (sample)", status="active", credit_limit=Decimal("1000"),
                balance=Decimal("0"), customer_since=date(2020, 1, 1), open_invoices=[])
    return Customer(**(base | kw))


@pytest.mark.parametrize("c, amount, action", [
    (cust(), "500.00", "recommend-release"),
    (cust(balance=Decimal("800")), "500.00", "escalate-limit"),
    (cust(status="closed"), "1.00", "hold"),
    (cust(open_invoices=[Invoice(invoice="I", due=date(2026, 9, 1), amount=Decimal("5"), state="disputed", days_overdue=90)]), "1.00", "hold"),
])
def test_policy(c, amount, action):
    assert agent.policy({"SalesOrder": "X", "TotalNetAmount": amount}, c).action == action
