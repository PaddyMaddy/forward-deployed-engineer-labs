"""Tickets API: role-based access control in the app, row-level security in the database.

Roles (from the Entra ID app roles in production): viewer, agent, admin.
   viewer: list tickets               agent: list (incl. confidential) + close        admin: everything
The tenant comes from the token (tid). DEV ONLY: here the identity comes from the X-Dev-User header so the
authorisation rules can be practised without a tenant. Never ship the dev header to production.

Run:  DATABASE_URL=postgresql://pm_app:change-me-locally@localhost:5432/helpdesk uvicorn app.main:app --port 8000
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from fastapi import Depends, FastAPI, Header, HTTPException

PERMISSIONS = {"viewer": {"tickets:read"}, "agent": {"tickets:read", "tickets:close"},
               "admin": {"tickets:read", "tickets:close", "tickets:create"}}
DEV_USERS = {"paddy": ("paddymaddy", "admin"), "maddy": ("paddymaddy", "agent"), "guest": ("paddymaddy", "viewer"),
             "acme.user": ("acme-sample", "agent")}


@dataclass(frozen=True)
class User:
    name: str
    tenant: str
    role: str


def current_user(x_dev_user: str = Header(default="")) -> User:
    if os.getenv("DEV_AUTH") != "1" or x_dev_user not in DEV_USERS:
        raise HTTPException(401, "unauthenticated")
    tenant, role = DEV_USERS[x_dev_user]
    return User(x_dev_user, tenant, role)


def require(permission: str):
    def dep(u: User = Depends(current_user)) -> User:
        if permission not in PERMISSIONS[u.role]:
            raise HTTPException(403, f"role {u.role} lacks {permission}")
        return u
    return dep


app = FastAPI(title="PaddyMaddy Tickets (RBAC + RLS)")


def repo():
    if not hasattr(app.state, "repo"):
        from app.repo import PgRepo
        app.state.repo = PgRepo(os.environ["DATABASE_URL"])
    return app.state.repo


@app.get("/tickets")
def list_tickets(u: User = Depends(require("tickets:read"))):
    return repo().list_tickets(u.tenant, u.role)


@app.post("/tickets/{ticket_id}/close")
def close(ticket_id: int, u: User = Depends(require("tickets:close"))):
    if repo().close_ticket(u.tenant, u.role, ticket_id) == 0:
        raise HTTPException(404, "ticket not found")      # another tenant's ticket looks the same as a missing one
    return {"closed": ticket_id}
