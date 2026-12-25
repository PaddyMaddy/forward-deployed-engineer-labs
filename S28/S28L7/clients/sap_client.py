"""SAP S/4HANA Cloud OData V2 client (works with the SAP Business Accelerator Hub sandbox and with the local mock).

Sandbox:  base_url = https://sandbox.api.sap.com/s4hanacloud/sap/opu/odata/sap, api_key = your key from the hub
Local:    base_url = http://127.0.0.1:8082/s4hanacloud/sap/opu/odata/sap,  api_key = any text
"""
from __future__ import annotations

import re
from datetime import date, datetime, timezone

import httpx


def parse_odata_date(value: str | None) -> date | None:
    """OData V2 JSON dates look like /Date(1763510400000)/ (milliseconds since 1970, UTC)."""
    if not value:
        return None
    m = re.fullmatch(r"/Date\((-?\d+)(?:[+-]\d{4})?\)/", value)
    if not m:
        raise ValueError(f"Not an OData V2 date: {value!r}")
    return datetime.fromtimestamp(int(m.group(1)) / 1000, tz=timezone.utc).date()


class SapODataClient:
    def __init__(self, base_url: str, api_key: str, http: httpx.Client | None = None, timeout: float = 20):
        self.base = base_url.rstrip("/")
        self.http = http or httpx.Client(timeout=timeout)
        self.headers = {"APIKey": api_key, "Accept": "application/json"}

    def _get(self, path: str, params: dict | None = None) -> dict:
        r = self.http.get(f"{self.base}/{path}", params=params, headers=self.headers)
        if r.status_code == 401:
            raise PermissionError("SAP sandbox rejected the request: check the APIKey header (see .env.example)")
        r.raise_for_status()
        return r.json()["d"]

    def business_partners(self, top: int = 5, filter: str | None = None,
                          select: str = "BusinessPartner,BusinessPartnerFullName,Industry,IsMarkedForArchiving") -> list[dict]:
        params = {"$top": top, "$select": select, "$inlinecount": "allpages"}
        if filter:
            params["$filter"] = filter
        return self._get("API_BUSINESS_PARTNER/A_BusinessPartner", params)["results"]

    def business_partner(self, bp_id: str) -> dict:
        return self._get(f"API_BUSINESS_PARTNER/A_BusinessPartner('{bp_id}')")

    def sales_orders(self, filter: str | None = None, top: int = 50) -> list[dict]:
        params = {"$top": top, "$orderby": "SalesOrder",
                  "$select": "SalesOrder,SoldToParty,TotalNetAmount,TransactionCurrency,TotalCreditCheckStatus,"
                             "OverallSDProcessStatus,RequestedDeliveryDate"}
        if filter:
            params["$filter"] = filter
        return self._get("API_SALES_ORDER_SRV/A_SalesOrder", params)["results"]

    def credit_blocked_orders(self) -> list[dict]:
        """TotalCreditCheckStatus 'B' = credit check not passed (order is blocked)."""
        return self.sales_orders(filter="TotalCreditCheckStatus eq 'B'")
