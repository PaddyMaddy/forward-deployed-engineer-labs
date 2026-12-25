"""Secure enterprise AI portal (multi-tenant): SSO tokens, roles, tenant isolation, permission-aware answers,
a service account with a rotating API key, and a tamper-evident audit trail.

  POST /ask              scope Portal.Ask       answers only from documents of the caller's tenant and groups
  GET  /tickets          app role Portal.Agent  tickets of the caller's tenant (RLS in PostgreSQL)
  GET  /admin/audit      app role Portal.Admin  verifies the audit chain
  GET  /reports/counts   X-API-Key              service account: counts per tenant, no content

Run:  uvicorn portal.main:app --port 8000   (ENTRA_TENANT_ID / API_CLIENT_ID for real tokens; see .env.example)
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from portal.audit_log import AuditLog
from portal.auth import Principal, from_env, require_role, require_scope
from portal.keys import KeyStore
from portal.retriever import Index, load

HERE = Path(__file__).resolve().parent.parent
TENANTS = {  # Entra tenant id (tid) -> portal tenant. Only onboarded tenants get in (multi-tenant app registration).
    "8f2d3c1a-5b6e-4d7f-9a0b-1c2d3e4f5a6b": "paddymaddy",
    "2b4d6f80-1a3c-4e5f-8a9b-0c1d2e3f4a5b": "acme-sample",
}
TICKETS = [{"id": 1, "tenant": "paddymaddy", "title": "VPN drops every 10 minutes"},
           {"id": 2, "tenant": "paddymaddy", "title": "Payroll export job failed overnight"},
           {"id": 3, "tenant": "acme-sample", "title": "Acme (sample): printer offline on floor 3"}]


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not hasattr(app.state, "validator"):
        app.state.validator = from_env(allowed_tenants=set(TENANTS))
    app.state.index = Index(load(HERE / "data" / "documents.jsonl"))
    app.state.audit = AuditLog(Path(os.getenv("AUDIT_FILE", HERE / "out" / "portal-audit.jsonl")))
    if not hasattr(app.state, "keys"):
        app.state.keys = KeyStore()
    yield


app = FastAPI(title="PaddyMaddy Secure AI Portal", lifespan=lifespan)


def tenant_of(p: Principal) -> str:
    return TENANTS[p.tenant]


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


def answer_from(question: str, docs) -> str:
    """Offline stand-in for the LLM call: an extractive answer with citations. In production the same context
    (and nothing else) goes to the model, with the instruction to answer only from it."""
    if not docs:
        return "I could not find anything you have access to about that."
    return " ".join(f"{d.text} [{d.id}]" for d in docs[:2])


@app.post("/ask")
def ask(q: Question, p: Principal = Depends(require_scope("Portal.Ask"))):
    tenant = tenant_of(p)
    docs = app.state.index.search(q.question, tenant, set(p.groups))
    app.state.audit.write(p.username, "ai.ask", tenant=tenant, question=q.question, context_docs=[d.id for d in docs])
    return {"tenant": tenant, "answer": answer_from(q.question, docs), "sources": [d.id for d in docs]}


@app.get("/tickets")
def tickets(p: Principal = Depends(require_role("Portal.Agent"))):
    tenant = tenant_of(p)
    if os.getenv("DATABASE_URL"):                                   # production path: RLS does the filtering
        from portal.repo import PgRepo
        return PgRepo(os.environ["DATABASE_URL"]).list_tickets(tenant, "agent")
    return [t for t in TICKETS if t["tenant"] == tenant]           # practice path without PostgreSQL


@app.get("/admin/audit")
def audit(p: Principal = Depends(require_role("Portal.Admin"))):
    ok, line = app.state.audit.verify()
    return {"chain_ok": ok, "first_bad_line": line}


@app.get("/reports/counts")
def counts(x_api_key: str = Header(default="")):
    client = app.state.keys.verify(x_api_key)
    if client != "reporting-job":
        raise HTTPException(401, "invalid API key")
    app.state.audit.write(f"service:{client}", "report.counts")
    return {t: sum(1 for x in TICKETS if x["tenant"] == t) for t in sorted(set(TENANTS.values()))}
