"""Webhook consumer API: verify the signature, store the event in the durable inbox, answer in milliseconds."""
from __future__ import annotations

import os
from functools import lru_cache

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse

from .inbox import Conflict, Inbox
from .signing import SignatureError, verify

app = FastAPI(title="PaddyMaddy incident webhook consumer", version="1.0.0")


@lru_cache
def get_inbox() -> Inbox:
    return Inbox(os.getenv("INBOX_DB", "inbox.db"))


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/webhooks/servicenow", status_code=202)
async def receive(request: Request, webhook_id: str | None = Header(default=None), webhook_timestamp: str | None = Header(default=None),
                  webhook_signature: str | None = Header(default=None), inbox: Inbox = Depends(get_inbox)):
    body = await request.body()
    try:
        verify(os.environ["WEBHOOK_SECRET"], webhook_id, webhook_timestamp, body, webhook_signature)
    except SignatureError as e:
        raise HTTPException(401, str(e)) from None
    try:
        new = inbox.accept(webhook_id, body)
    except Conflict:
        raise HTTPException(409, "webhook-id reused with a different payload") from None
    if not new:
        return JSONResponse({"status": "duplicate", "id": webhook_id}, status_code=200)
    return {"status": "accepted", "id": webhook_id}


@app.get("/admin/stats")
def stats(inbox: Inbox = Depends(get_inbox)) -> dict:
    return inbox.stats()


@app.get("/admin/events")
def events(status: str | None = None, inbox: Inbox = Depends(get_inbox)) -> list[dict]:
    return inbox.events(status)


@app.post("/admin/events/{webhook_id}/replay")
def replay(webhook_id: str, inbox: Inbox = Depends(get_inbox)) -> dict:
    if not inbox.replay(webhook_id):
        raise HTTPException(404, "no dead event with this id")
    return {"status": "pending", "id": webhook_id}
