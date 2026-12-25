"""Check that the enterprise sandboxes answer: ServiceNow (PDI or the local mock) and SAP Business Accelerator Hub.

Usage:  python sandbox_check.py            reads .env in this folder
Prints one line per system. Secrets are never printed.
"""
from __future__ import annotations

import os
import sys

import httpx
from dotenv import load_dotenv

SAP_URL = ("https://sandbox.api.sap.com/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER/"
           "A_BusinessPartner?$top=1&$format=json")


def check_servicenow(client: httpx.Client) -> str:
    base = os.getenv("SN_INSTANCE_URL", "").rstrip("/")
    if not base:
        return "ServiceNow : SKIPPED (SN_INSTANCE_URL not set)"
    r = client.get(f"{base}/api/now/table/incident", params={"sysparm_limit": 1, "sysparm_fields": "number"},
                   auth=(os.getenv("SN_USER", ""), os.getenv("SN_PASSWORD", "")), headers={"Accept": "application/json"})
    if r.status_code == 200:
        rows = r.json().get("result", [])
        first = rows[0]["number"] if rows else "no rows"
        return f"ServiceNow : OK  {base}  first incident {first}"
    return f"ServiceNow : FAIL {r.status_code} {r.text[:80]}"


def check_sap(client: httpx.Client) -> str:
    key = os.getenv("SAP_API_KEY", "")
    if not key:
        return "SAP sandbox: SKIPPED (SAP_API_KEY not set)"
    r = client.get(SAP_URL, headers={"APIKey": key, "Accept": "application/json"})
    if r.status_code == 200:
        rows = r.json().get("d", {}).get("results", [])
        bp = rows[0].get("BusinessPartner") if rows else "no rows"
        return f"SAP sandbox: OK  API_BUSINESS_PARTNER first partner {bp}"
    return f"SAP sandbox: FAIL {r.status_code} (check the API key; the sandbox is read-only)"


def main() -> int:
    load_dotenv()
    with httpx.Client(timeout=20) as client:
        lines = [check_servicenow(client), check_sap(client)]
    print("\n".join(lines))
    return 1 if any(" FAIL" in x for x in lines) else 0


if __name__ == "__main__":
    sys.exit(main())
