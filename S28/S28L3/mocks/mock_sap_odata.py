"""Mock SAP S/4HANA Cloud OData V2 APIs: a local stand-in for the SAP Business Accelerator Hub sandbox.

It follows the shape of the real sandbox APIs API_BUSINESS_PARTNER (entity set A_BusinessPartner) and
API_SALES_ORDER_SRV (A_SalesOrder): same paths, OData V2 JSON ({"d": {"results": [...]}}), __metadata, /Date(ms)/
dates, $top, $skip, $select, $filter (eq, ne, gt, lt joined with "and"), $orderby, $inlinecount=allpages, one entity
by key, a trimmed $metadata document, and the APIKey header the sandbox asks for.
It is NOT SAP: no authorisations, no business logic, sample data only (PaddyMaddy).

Run:  uvicorn mock_sap_odata:app --port 8082
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

app = FastAPI(title="Mock SAP OData V2 (local)", version="1.0")
ROOT = "/s4hanacloud/sap/opu/odata/sap"


def odata_date(y: int, m: int, d: int) -> str:
    ms = int(datetime(y, m, d, tzinfo=timezone.utc).timestamp() * 1000)
    return f"/Date({ms})/"


PARTNERS = [
    {"BusinessPartner": "1000100", "BusinessPartnerFullName": "PaddyMaddy Retail (sample)", "BusinessPartnerCategory": "2",
     "BusinessPartnerGrouping": "BP02", "Industry": "RETL", "SearchTerm1": "PMRETAIL", "CreationDate": odata_date(2024, 3, 4),
     "IsMarkedForArchiving": False},
    {"BusinessPartner": "1000101", "BusinessPartnerFullName": "Acme Retail (sample)", "BusinessPartnerCategory": "2",
     "BusinessPartnerGrouping": "BP02", "Industry": "RETL", "SearchTerm1": "ACME", "CreationDate": odata_date(2023, 11, 20),
     "IsMarkedForArchiving": False},
    {"BusinessPartner": "1000102", "BusinessPartnerFullName": "Nordic Parts (sample)", "BusinessPartnerCategory": "2",
     "BusinessPartnerGrouping": "BP02", "Industry": "MANU", "SearchTerm1": "NORDIC", "CreationDate": odata_date(2022, 6, 1),
     "IsMarkedForArchiving": False},
    {"BusinessPartner": "1000103", "BusinessPartnerFullName": "Old Ledger Traders (sample)", "BusinessPartnerCategory": "2",
     "BusinessPartnerGrouping": "BP02", "Industry": "WHOL", "SearchTerm1": "OLDLEDGER", "CreationDate": odata_date(2015, 1, 12),
     "IsMarkedForArchiving": True},
]
ORDERS = [
    {"SalesOrder": "4000001", "SalesOrderType": "OR", "SalesOrganization": "1710", "SoldToParty": "1000100",
     "TotalNetAmount": "12500.00", "TransactionCurrency": "USD", "OverallSDProcessStatus": "A", "TotalCreditCheckStatus": "A",
     "CreationDate": odata_date(2026, 11, 2), "RequestedDeliveryDate": odata_date(2026, 11, 20)},
    {"SalesOrder": "4000002", "SalesOrderType": "OR", "SalesOrganization": "1710", "SoldToParty": "1000101",
     "TotalNetAmount": "48200.00", "TransactionCurrency": "USD", "OverallSDProcessStatus": "A", "TotalCreditCheckStatus": "B",
     "CreationDate": odata_date(2026, 11, 18), "RequestedDeliveryDate": odata_date(2026, 12, 5)},
    {"SalesOrder": "4000003", "SalesOrderType": "OR", "SalesOrganization": "1710", "SoldToParty": "1000102",
     "TotalNetAmount": "7300.00", "TransactionCurrency": "EUR", "OverallSDProcessStatus": "C", "TotalCreditCheckStatus": "A",
     "CreationDate": odata_date(2026, 10, 30), "RequestedDeliveryDate": odata_date(2026, 11, 10)},
    {"SalesOrder": "4000004", "SalesOrderType": "OR", "SalesOrganization": "1710", "SoldToParty": "1000100",
     "TotalNetAmount": "12000.00", "TransactionCurrency": "USD", "OverallSDProcessStatus": "A", "TotalCreditCheckStatus": "B",
     "CreationDate": odata_date(2026, 11, 25), "RequestedDeliveryDate": odata_date(2026, 12, 12)},
]
SETS = {
    "API_BUSINESS_PARTNER": {"A_BusinessPartner": (PARTNERS, "BusinessPartner")},
    "API_SALES_ORDER_SRV": {"A_SalesOrder": (ORDERS, "SalesOrder")},
}
METADATA = """<?xml version="1.0" encoding="utf-8"?>
<edmx:Edmx Version="1.0" xmlns:edmx="http://schemas.microsoft.com/ado/2007/06/edmx">
 <edmx:DataServices m:DataServiceVersion="2.0" xmlns:m="http://schemas.microsoft.com/ado/2007/08/dataservices/metadata">
  <Schema Namespace="{svc}" xmlns="http://schemas.microsoft.com/ado/2008/09/edm">
{types}
  </Schema>
 </edmx:DataServices>
</edmx:Edmx>"""


def _fault(status: int, text: str, code: str) -> JSONResponse:
    # The sandbox gateway answers a missing key with this fault shape; OData errors use {"error": {...}}.
    return JSONResponse(status_code=status, content={"fault": {"faultstring": text, "detail": {"errorcode": code}}})


def _odata_error(status: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"code": "/IWBEP/CM_MGW_RT/020",
                                                               "message": {"lang": "en", "value": message}}})


def _value(raw: str):
    raw = raw.strip()
    if raw.startswith("'") and raw.endswith("'"):
        return raw[1:-1]
    if raw in ("true", "false"):
        return raw == "true"
    return Decimal(raw)


def _cmp(left, op: str, right) -> bool:
    if isinstance(right, Decimal):
        try:
            left = Decimal(str(left))
        except InvalidOperation:
            return False
    return {"eq": left == right, "ne": left != right, "gt": left > right, "lt": left < right,
            "ge": left >= right, "le": left <= right}[op]


def _filter(rows: list[dict], expr: str) -> list[dict]:
    """$filter subset: Field op value [and Field op value ...]."""
    conds = []
    for part in re.split(r"\s+and\s+", expr.strip()):
        m = re.fullmatch(r"(\w+)\s+(eq|ne|gt|lt|ge|le)\s+(.+)", part.strip())
        if not m:
            raise ValueError(f"Unsupported $filter: {part}")
        conds.append((m.group(1), m.group(2), _value(m.group(3))))
    return [r for r in rows if all(f in r and _cmp(r[f], op, v) for f, op, v in conds)]


def _meta(base: str, svc: str, eset: str, key: str, row: dict) -> dict:
    uri = f"{base}{ROOT}/{svc}/{eset}('{row[key]}')"
    return {"__metadata": {"id": uri, "uri": uri, "type": f"{svc}.{eset}Type"}, **row}


def _check_key(request: Request):
    if not request.headers.get("APIKey"):
        return _fault(401, "Failed to resolve API Key variable request.header.apikey", "steps.oauth.v2.FailedToResolveAPIKey")
    return None


@app.get(ROOT + "/{svc}/$metadata")
def metadata(svc: str, request: Request):
    if (bad := _check_key(request)):
        return bad
    if svc not in SETS:
        return _odata_error(404, f"Service {svc} not found")
    types = []
    for eset, (rows, key) in SETS[svc].items():
        props = "\n".join(f'    <Property Name="{p}" Type="Edm.String"/>' for p in rows[0])
        types.append(f'   <EntityType Name="{eset}Type"><Key><PropertyRef Name="{key}"/></Key>\n{props}\n   </EntityType>')
    return Response(METADATA.format(svc=svc, types="\n".join(types)), media_type="application/xml")


@app.get(ROOT + "/{svc}/{eset_and_key}")
def read(svc: str, eset_and_key: str, request: Request):
    if (bad := _check_key(request)):
        return bad
    m = re.fullmatch(r"(\w+)(?:\('([^']+)'\))?", eset_and_key)
    if not m or svc not in SETS or m.group(1) not in SETS[svc]:
        return _odata_error(404, f"Resource not found for segment '{eset_and_key}'")
    eset, key_value = m.group(1), m.group(2)
    rows, key = SETS[svc][eset]
    base = str(request.base_url).rstrip("/")
    q = request.query_params
    if key_value is not None:
        row = next((r for r in rows if r[key] == key_value), None)
        if not row:
            return _odata_error(404, f"Resource not found for segment '{eset}Type'")
        return {"d": _meta(base, svc, eset, key, row)}
    try:
        out = _filter(rows, q["$filter"]) if q.get("$filter") else list(rows)
    except ValueError as e:
        return _odata_error(400, str(e))
    if q.get("$orderby"):
        field, _, direction = q["$orderby"].partition(" ")
        out.sort(key=lambda r: str(r.get(field, "")), reverse=direction.strip().lower() == "desc")
    count = len(out)
    skip, top = int(q.get("$skip", 0)), int(q.get("$top", 1000))
    out = out[skip: skip + top]
    if q.get("$select"):
        keep = [s.strip() for s in q["$select"].split(",")]
        out = [{k: r[k] for k in keep if k in r} | {key: r[key]} for r in out]
    body = {"results": [_meta(base, svc, eset, key, r) for r in out]}
    if q.get("$inlinecount") == "allpages":
        body["__count"] = str(count)
    return {"d": body}
