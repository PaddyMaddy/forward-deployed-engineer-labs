"""Mock Salesforce REST API: a local stand-in for a Salesforce Developer Edition org.

It follows the shape of the real REST API for what this course uses: OAuth 2.0 client credentials token endpoint,
/services/data/ version list, SOQL /query (SELECT ... FROM ... WHERE a = 'x' AND ... ORDER BY ... LIMIT n),
sobjects read / create / update, the error list format and record "attributes". API version 68.0 (Winter '27).
It is NOT Salesforce: no sharing rules, triggers or flows; sample data only (PaddyMaddy).

Run:  uvicorn mock_salesforce:app --port 8083
"""
from __future__ import annotations

import os
import re
import secrets
import time

from fastapi import FastAPI, Form, Header, Request
from fastapi.responses import JSONResponse, Response

API = "68.0"
CLIENT_ID = os.getenv("SF_CLIENT_ID", "paddymaddy-local-client")
CLIENT_SECRET = os.getenv("SF_CLIENT_SECRET", "change-me-locally")
app = FastAPI(title="Mock Salesforce REST API (local)", version="1.0")
TOKENS: set[str] = set()


def _seed() -> dict[str, dict[str, dict]]:
    acc = {
        "001PM000000AbCdYAK": {"Name": "PaddyMaddy Retail (sample)", "AccountNumber": "1000100", "Industry": "Retail",
                               "OwnerName__c": "Paddy", "Rating": "Hot"},
        "001PM000000AbCeYAK": {"Name": "Acme Retail (sample)", "AccountNumber": "1000101", "Industry": "Retail",
                               "OwnerName__c": "Maddy", "Rating": "Warm"},
        "001PM000000AbCfYAK": {"Name": "Nordic Parts (sample)", "AccountNumber": "1000102", "Industry": "Manufacturing",
                               "OwnerName__c": "Maddy", "Rating": "Cold"},
    }
    cases = {
        "500PM000001XyZ1YAK": {"Subject": "Late delivery on order 4000001", "Status": "New", "Priority": "Medium",
                               "AccountId": "001PM000000AbCdYAK", "Origin": "Email"},
        "500PM000001XyZ2YAK": {"Subject": "Invoice dispute for October", "Status": "Working", "Priority": "High",
                               "AccountId": "001PM000000AbCeYAK", "Origin": "Phone"},
    }
    return {"Account": acc, "Case": cases}


DB = _seed()


def reset() -> None:
    global DB
    DB = _seed()
    TOKENS.clear()


def _err(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content=[{"message": message, "errorCode": code}])


def _record(sobject: str, rid: str, fields: list[str] | None = None) -> dict:
    rec = {"Id": rid, **DB[sobject][rid]}
    if fields:
        rec = {k: rec.get(k) for k in fields}
    return {"attributes": {"type": sobject, "url": f"/services/data/v{API}/sobjects/{sobject}/{rid}"}, **rec}


def _auth(authorization: str | None):
    if not authorization or not authorization.startswith("Bearer ") or authorization[7:] not in TOKENS:
        return _err(401, "INVALID_SESSION_ID", "Session expired or invalid")
    return None


@app.post("/services/oauth2/token")
def token(request: Request, grant_type: str = Form(...), client_id: str = Form(...), client_secret: str = Form(...)):
    if grant_type != "client_credentials":
        return JSONResponse(status_code=400, content={"error": "unsupported_grant_type", "error_description": "grant type not supported"})
    if not (secrets.compare_digest(client_id, CLIENT_ID) and secrets.compare_digest(client_secret, CLIENT_SECRET)):
        return JSONResponse(status_code=400, content={"error": "invalid_client", "error_description": "invalid client credentials"})
    tok = "00DPM0000000001!" + secrets.token_urlsafe(24)
    TOKENS.add(tok)
    return {"access_token": tok, "instance_url": str(request.base_url).rstrip("/"), "id": "https://login.salesforce.com/id/00DPM0000000001/005PM0000000001",
            "token_type": "Bearer", "issued_at": str(int(time.time() * 1000)), "signature": secrets.token_urlsafe(16)}


@app.get("/services/data/")
def versions():
    return [{"label": "Summer '26", "url": "/services/data/v67.0", "version": "67.0"},
            {"label": "Winter '27", "url": f"/services/data/v{API}", "version": API}]


SOQL = re.compile(r"SELECT\s+(?P<fields>.+?)\s+FROM\s+(?P<obj>\w+)(?:\s+WHERE\s+(?P<where>.+?))?"
                  r"(?:\s+ORDER\s+BY\s+(?P<order>\w+)(?:\s+(?P<dir>ASC|DESC))?)?(?:\s+LIMIT\s+(?P<limit>\d+))?\s*$", re.I | re.S)


@app.get("/services/data/v{ver}/query")
def query(ver: str, q: str, authorization: str | None = Header(default=None)):
    if (bad := _auth(authorization)):
        return bad
    m = SOQL.match(q.strip())
    if not m or m["obj"] not in DB:
        return _err(400, "MALFORMED_QUERY", f"unexpected token in query: {q[:60]}")
    fields = [x.strip() for x in m["fields"].split(",")]
    rows = list(DB[m["obj"]].keys())
    if m["where"]:
        for cond in re.split(r"\s+AND\s+", m["where"], flags=re.I):
            k, _, v = cond.partition("=")
            k, v = k.strip(), v.strip().strip("'")
            rows = [r for r in rows if str(({"Id": r} | DB[m["obj"]][r]).get(k, "")) == v]
    if m["order"]:
        rows.sort(key=lambda r: str(DB[m["obj"]][r].get(m["order"], "")), reverse=(m["dir"] or "").upper() == "DESC")
    if m["limit"]:
        rows = rows[: int(m["limit"])]
    return {"totalSize": len(rows), "done": True, "records": [_record(m["obj"], r, fields) for r in rows]}


@app.get("/services/data/v{ver}/sobjects/{sobject}/{rid}")
def get_record(ver: str, sobject: str, rid: str, authorization: str | None = Header(default=None)):
    if (bad := _auth(authorization)):
        return bad
    if sobject not in DB or rid not in DB[sobject]:
        return _err(404, "NOT_FOUND", "The requested resource does not exist")
    return _record(sobject, rid)


@app.post("/services/data/v{ver}/sobjects/{sobject}", status_code=201)
async def create(ver: str, sobject: str, request: Request, authorization: str | None = Header(default=None)):
    if (bad := _auth(authorization)):
        return bad
    if sobject not in DB:
        return _err(404, "NOT_FOUND", f"sObject type '{sobject}' is not supported.")
    body = await request.json()
    if sobject == "Case" and not body.get("Subject"):
        return _err(400, "REQUIRED_FIELD_MISSING", "Required fields are missing: [Subject]")
    prefix = {"Account": "001", "Case": "500"}[sobject]
    rid = f"{prefix}PM{secrets.token_hex(5).upper()}{'YAK'}"[:18].ljust(18, "A")
    DB[sobject][rid] = {"Status": "New", **body} if sobject == "Case" else dict(body)
    return {"id": rid, "success": True, "errors": []}


@app.patch("/services/data/v{ver}/sobjects/{sobject}/{rid}")
async def update(ver: str, sobject: str, rid: str, request: Request, authorization: str | None = Header(default=None)):
    if (bad := _auth(authorization)):
        return bad
    if sobject not in DB or rid not in DB[sobject]:
        return _err(404, "NOT_FOUND", "The requested resource does not exist")
    DB[sobject][rid].update(await request.json())
    return Response(status_code=204)
