"""Tickets API protected by Entra ID tokens: /me (any valid token), /tickets (scope Tickets.Read),
/admin/audit (app role Tickets.Admin).   Run: uvicorn api.main:app --port 8000  (ENTRA_TENANT_ID, API_CLIENT_ID set)"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

from api.auth import Principal, current_principal, from_env, require_role, require_scope


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not hasattr(app.state, "validator"):          # tests set their own validator first
        app.state.validator = from_env()
    yield


app = FastAPI(title="PaddyMaddy Tickets API", lifespan=lifespan)
TICKETS = [{"id": 101, "title": "VPN drops every 10 minutes", "owner": "paddy"},
           {"id": 102, "title": "Invoice approval email not received", "owner": "maddy"}]


@app.get("/me")
def me(p: Principal = Depends(current_principal)):
    return {"user": p.username, "tenant": p.tenant, "scopes": sorted(p.scopes), "roles": sorted(p.roles)}


@app.get("/tickets")
def tickets(p: Principal = Depends(require_scope("Tickets.Read"))):
    return TICKETS


@app.get("/admin/audit")
def audit(p: Principal = Depends(require_role("Tickets.Admin"))):
    return {"status": "ok", "checked_by": p.username}
