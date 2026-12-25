"""Mock ServiceNow Table API: a local stand-in for a ServiceNow Personal Developer Instance (PDI).

Use it when a PDI is not available or has been reclaimed. It follows the shape of the real Table API
(/api/now/table/<table>, basic auth, {"result": ...} bodies, sysparm_query / sysparm_limit / sysparm_offset /
sysparm_fields, X-Total-Count) for the tables this course uses: incident, sys_user, kb_knowledge.
It is NOT ServiceNow: no business rules, ACLs, workflows or UI. Data is sample data (PaddyMaddy), in memory.

Run:   uvicorn mock_servicenow:app --port 8081
Auth:  user / password from SN_USER / SN_PASSWORD (default: paddy.admin / change-me-locally)
"""
from __future__ import annotations

import base64
import os
import secrets
import uuid
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response
from fastapi.responses import JSONResponse

USER = os.getenv("SN_USER", "paddy.admin")
PASSWORD = os.getenv("SN_PASSWORD", "change-me-locally")
app = FastAPI(title="Mock ServiceNow Table API (local)", version="1.0")


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _sys_id() -> str:
    return uuid.uuid4().hex  # 32 hex characters, like a real sys_id


def _seed() -> dict[str, dict[str, dict]]:
    users = [("paddy", "Paddy", "paddy@paddymaddy.com"), ("maddy", "Maddy", "maddy@paddymaddy.com")]
    db: dict[str, dict[str, dict]] = {"incident": {}, "sys_user": {}, "kb_knowledge": {}}
    for uname, name, mail in users:
        sid = _sys_id()
        db["sys_user"][sid] = {"sys_id": sid, "user_name": uname, "name": name, "email": mail, "active": "true"}
    rows = [
        ("Payroll export job failed overnight", "2", "2", "Software"),
        ("VPN drops every 10 minutes for the Austin office", "2", "1", "Network"),
        ("Invoice approval email not received", "3", "1", "Inquiry / Help"),
        ("Laptop battery swelling", "1", "2", "Hardware"),
        ("Password reset link expired", "4", "6", "Inquiry / Help"),
    ]
    for i, (short, prio, state, cat) in enumerate(rows, 1):
        sid = _sys_id()
        db["incident"][sid] = {"sys_id": sid, "number": f"INC00100{i:02d}", "short_description": short,
                               "priority": prio, "state": state, "category": cat, "caller_id": "paddy",
                               "assignment_group": "PaddyMaddy Service Desk", "work_notes": "",
                               "sys_created_on": _now(), "sys_updated_on": _now()}
    for i, (title, text) in enumerate([
        ("How to reset your VPN profile", "Open the VPN client, remove the profile, sign in again with SSO."),
        ("Payroll export: rerun steps", "Check the export log, fix the failed record, rerun the export for the same day."),
    ], 1):
        sid = _sys_id()
        db["kb_knowledge"][sid] = {"sys_id": sid, "number": f"KB00100{i:02d}", "short_description": title,
                                   "text": text, "workflow_state": "published"}
    return db


DB = _seed()
COUNTERS = {"incident": 100 + len(DB["incident"])}


def reset() -> None:
    """Restore the sample data (used by the tests)."""
    global DB
    DB = _seed()
    COUNTERS["incident"] = 100 + len(DB["incident"])


def _fail(status: int, message: str, detail: str = "") -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": {"message": message, "detail": detail}, "status": "failure"})


def auth(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.startswith("Basic "):
        raise HTTPException(status_code=401, detail="User Not Authenticated")
    try:
        user, _, pw = base64.b64decode(authorization[6:]).decode().partition(":")
    except Exception:
        raise HTTPException(status_code=401, detail="User Not Authenticated")
    if not (secrets.compare_digest(user, USER) and secrets.compare_digest(pw, PASSWORD)):
        raise HTTPException(status_code=401, detail="User Not Authenticated")
    return user


@app.exception_handler(HTTPException)
async def _http_error(_: Request, exc: HTTPException):
    return _fail(exc.status_code, str(exc.detail), "Required to provide Auth information" if exc.status_code == 401 else "")


def _table(name: str) -> dict[str, dict]:
    if name not in DB:
        raise HTTPException(status_code=400, detail=f"Invalid table {name}")
    return DB[name]


def _match(rec: dict, query: str) -> bool:
    """A small subset of encoded queries: a=b, a!=b, aLIKEtext, joined with ^ (AND)."""
    for part in filter(None, query.split("^")):
        if part.startswith("ORDERBY"):
            continue
        if "!=" in part:
            k, v = part.split("!=", 1)
            if str(rec.get(k, "")) == v:
                return False
        elif "LIKE" in part:
            k, v = part.split("LIKE", 1)
            if v.lower() not in str(rec.get(k, "")).lower():
                return False
        elif "=" in part:
            k, v = part.split("=", 1)
            if str(rec.get(k, "")) != v:
                return False
    return True


def _fields(rec: dict, fields: str | None) -> dict:
    if not fields:
        return rec
    keep = [x.strip() for x in fields.split(",") if x.strip()]
    return {k: rec.get(k, "") for k in keep}


@app.get("/api/now/table/{table}")
def list_records(table: str, response: Response, sysparm_query: str = "", sysparm_limit: int = 10000,
                 sysparm_offset: int = 0, sysparm_fields: str | None = None, _: str = Depends(auth)):
    rows = [r for r in _table(table).values() if _match(r, sysparm_query)]
    order = [p for p in sysparm_query.split("^") if p.startswith("ORDERBY")]
    for p in reversed(order):
        desc = p.startswith("ORDERBYDESC")
        key = p[len("ORDERBYDESC"):] if desc else p[len("ORDERBY"):]
        rows.sort(key=lambda r: str(r.get(key, "")), reverse=desc)
    response.headers["X-Total-Count"] = str(len(rows))
    page = rows[sysparm_offset: sysparm_offset + sysparm_limit]
    return {"result": [_fields(r, sysparm_fields) for r in page]}


@app.get("/api/now/table/{table}/{sys_id}")
def get_record(table: str, sys_id: str, sysparm_fields: str | None = None, _: str = Depends(auth)):
    rec = _table(table).get(sys_id)
    if not rec:
        return _fail(404, "No Record found", "Record doesn't exist or ACL restricts the record retrieval")
    return {"result": _fields(rec, sysparm_fields)}


@app.post("/api/now/table/{table}", status_code=201)
async def create_record(table: str, request: Request, _: str = Depends(auth)):
    body = await request.json()
    tbl = _table(table)
    sid = _sys_id()
    rec = {"sys_id": sid, "sys_created_on": _now(), "sys_updated_on": _now(), **{k: str(v) for k, v in body.items()}}
    if table == "incident":
        COUNTERS["incident"] += 1
        rec.setdefault("number", f"INC0010{COUNTERS['incident']:03d}")
        rec.setdefault("state", "1")
        rec.setdefault("priority", "4")
    tbl[sid] = rec
    return {"result": rec}


@app.patch("/api/now/table/{table}/{sys_id}")
@app.put("/api/now/table/{table}/{sys_id}")
async def update_record(table: str, sys_id: str, request: Request, _: str = Depends(auth)):
    rec = _table(table).get(sys_id)
    if not rec:
        return _fail(404, "No Record found", "Record doesn't exist or ACL restricts the record retrieval")
    body = await request.json()
    for k, v in body.items():
        if k == "work_notes" and v:
            rec["work_notes"] = (rec.get("work_notes", "") + f"\n[{_now()}] {v}").strip()
        elif k != "sys_id":
            rec[k] = str(v)
    rec["sys_updated_on"] = _now()
    return {"result": rec}


@app.delete("/api/now/table/{table}/{sys_id}", status_code=204)
def delete_record(table: str, sys_id: str, _: str = Depends(auth)):
    if _table(table).pop(sys_id, None) is None:
        return _fail(404, "No Record found", "Record doesn't exist or ACL restricts the record retrieval")
    return Response(status_code=204)
