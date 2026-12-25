"""Run the explorer against the local mocks in-process (no ports), and check the API shapes."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import explore
import mock_salesforce
import mock_sap_odata
import mock_servicenow
from clients.sap_client import SapODataClient, parse_odata_date
from settings import Settings

S = Settings()


@pytest.fixture(autouse=True)
def fresh():
    mock_servicenow.reset()
    mock_salesforce.reset()


def test_sap_needs_api_key_like_the_sandbox():
    r = TestClient(mock_sap_odata.app).get("/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_BusinessPartner")
    assert r.status_code == 401
    assert r.json()["fault"]["detail"]["errorcode"] == "steps.oauth.v2.FailedToResolveAPIKey"


def test_sap_odata_v2_shape_filter_and_count():
    r = TestClient(mock_sap_odata.app).get("/s4hanacloud/sap/opu/odata/sap/API_SALES_ORDER_SRV/A_SalesOrder",
        params={"$filter": "TotalCreditCheckStatus eq 'B' and TotalNetAmount gt 40000", "$inlinecount": "allpages"},
        headers={"APIKey": "x"})
    d = r.json()["d"]
    assert d["__count"] == "1" and d["results"][0]["SalesOrder"] == "4000002"
    assert d["results"][0]["__metadata"]["type"] == "API_SALES_ORDER_SRV.A_SalesOrderType"


def test_sap_single_entity_and_metadata():
    c = TestClient(mock_sap_odata.app)
    bp = c.get("/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_BusinessPartner('1000100')", headers={"APIKey": "x"}).json()["d"]
    assert bp["BusinessPartnerFullName"] == "PaddyMaddy Retail (sample)"
    meta = c.get("/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER/$metadata", headers={"APIKey": "x"})
    assert meta.headers["content-type"].startswith("application/xml") and "A_BusinessPartnerType" in meta.text


def test_odata_date():
    assert str(parse_odata_date("/Date(1764892800000)/")) == "2025-12-05"


def test_salesforce_token_then_soql_and_bad_token():
    c = TestClient(mock_salesforce.app)
    bad = c.get("/services/data/v68.0/query", params={"q": "SELECT Id FROM Account"}, headers={"Authorization": "Bearer nope"})
    assert bad.status_code == 401 and bad.json()[0]["errorCode"] == "INVALID_SESSION_ID"
    lines = explore.explore_salesforce(S, c)
    assert "latest version 68.0" in lines[0] and len(lines) == 4


def test_explorer_output_all_three():
    sap = explore.explore_sap(S, TestClient(mock_sap_odata.app))
    sn = explore.explore_servicenow(S, TestClient(mock_servicenow.app))
    assert any("4000002" in x and "48200.00 USD" in x for x in sap)
    assert any("INC0010004" in x and "P1" in x for x in sn)
    print("\n".join(sap + sn))


def test_catalogue_lists_eight_systems():
    data = json.loads(Path(__file__).resolve().parents[1].joinpath("catalog", "enterprise_api_catalog.json").read_text())
    assert len(data["systems"]) == 8
