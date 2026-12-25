"""Explore three enterprise APIs side by side: SAP (OData V2), Salesforce (REST + SOQL), ServiceNow (Table API).

    python explore.py            # all three, against the local mocks unless .env points elsewhere
    python explore.py sap        # one system
"""
from __future__ import annotations

import sys

from clients.salesforce_client import SalesforceClient
from clients.sap_client import SapODataClient, parse_odata_date
from clients.servicenow_client import ServiceNowClient
from settings import Settings


def explore_sap(s: Settings, http=None) -> list[str]:
    sap = SapODataClient(s.sap_base, s.sap_key, http)
    out = ["SAP S/4HANA Cloud  API_BUSINESS_PARTNER / A_BusinessPartner ($top=3)"]
    for bp in sap.business_partners(top=3):
        out.append(f"  {bp['BusinessPartner']}  {bp['BusinessPartnerFullName']:<30} industry={bp['Industry']}")
    out.append("SAP S/4HANA Cloud  API_SALES_ORDER_SRV / A_SalesOrder  $filter=TotalCreditCheckStatus eq 'B'")
    for so in sap.credit_blocked_orders():
        out.append(f"  {so['SalesOrder']}  sold-to {so['SoldToParty']}  {so['TotalNetAmount']:>9} {so['TransactionCurrency']}"
                   f"  delivery {parse_odata_date(so['RequestedDeliveryDate'])}")
    return out


def explore_salesforce(s: Settings, http=None) -> list[str]:
    sf = SalesforceClient(s.sf_login, s.sf_client_id, s.sf_client_secret, http).connect()
    out = [f"Salesforce REST  latest version {sf.versions()[-1]['version']}  SOQL on Account"]
    for a in sf.query("SELECT Id, Name, AccountNumber, Rating FROM Account ORDER BY Name"):
        out.append(f"  {a['Id']}  {a['Name']:<30} SAP BP {a['AccountNumber']}  rating={a['Rating']}")
    return out


def explore_servicenow(s: Settings, http=None) -> list[str]:
    sn = ServiceNowClient(s.sn_url, s.sn_user, s.sn_password, http)
    out = ["ServiceNow Table API  incident  sysparm_query=priority=1 then priority=2 (ORDERBYnumber)"]
    for i in sn.incidents("priority=1^ORDERBYnumber") + sn.incidents("priority=2^ORDERBYnumber"):
        out.append(f"  {i['number']}  P{i['priority']}  {i['short_description']}")
    return out


SYSTEMS = {"sap": explore_sap, "salesforce": explore_salesforce, "servicenow": explore_servicenow}

if __name__ == "__main__":
    pick = sys.argv[1:] or list(SYSTEMS)
    for name in pick:
        print("\n".join(SYSTEMS[name](Settings())), "\n", flush=True)
