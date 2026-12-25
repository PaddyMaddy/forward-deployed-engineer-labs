"""Triage API for the PaaS platforms. They give the port in $PORT; start with:
uvicorn api.main:app --host 0.0.0.0 --port $PORT"""
from __future__ import annotations

import os
import secrets

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from triage_core import classify

app = FastAPI(title="PaddyMaddy triage API", version="1.0.0")


class Ticket(BaseModel):
    text: str = Field(min_length=5, max_length=5000)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "platform": os.getenv("RENDER_SERVICE_NAME") or os.getenv("RAILWAY_SERVICE_NAME") or os.getenv("REPL_SLUG") or "local"}


@app.post("/triage")
def triage(ticket: Ticket, authorization: str | None = Header(default=None)) -> dict:
    token = os.getenv("TRIAGE_API_TOKEN")
    if token and not (authorization and secrets.compare_digest(authorization, f"Bearer {token}")):
        raise HTTPException(401, "missing or wrong bearer token")
    t = classify(ticket.text)
    return {"queue": t.queue, "priority": t.priority, "reasons": t.reasons}
