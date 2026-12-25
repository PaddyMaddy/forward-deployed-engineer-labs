"""Webhook receiver for events from ServiceNow (outbound REST message) and Salesforce (Flow HTTP callout).

Every sender signs the raw body:  X-Signature: sha256=<hex HMAC-SHA256(secret, timestamp + "." + body)>
and sends X-Timestamp (Unix seconds). The receiver rejects bad signatures, replays older than 5 minutes and
duplicate event ids, then normalises each event into one shape for the AI app.

Run:  uvicorn webhook_receiver:app --port 8090   (needs WEBHOOK_SECRET in the environment)
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import time

from fastapi import FastAPI, Header, HTTPException, Request

app = FastAPI(title="PaddyMaddy enterprise webhook receiver")
SEEN: set[str] = set()
EVENTS: list[dict] = []
MAX_AGE = 300


def sign(secret: str, timestamp: str, body: bytes) -> str:
    mac = hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest()
    return f"sha256={mac}"


def normalise(source: str, payload: dict) -> dict:
    if source == "servicenow":       # fields the outbound REST message sends from the incident record
        return {"source": "servicenow", "event_id": payload["sys_id"] + ":" + payload["sys_updated_on"],
                "type": f"incident.{payload.get('operation', 'update')}", "record": payload["number"],
                "summary": payload.get("short_description", ""), "priority": payload.get("priority")}
    if source == "salesforce":       # body built in the Flow's HTTP callout action
        return {"source": "salesforce", "event_id": payload["eventId"], "type": f"case.{payload['changeType'].lower()}",
                "record": payload["recordId"], "summary": payload.get("subject", ""), "priority": payload.get("priority")}
    raise HTTPException(status_code=404, detail="unknown source")


@app.post("/webhooks/{source}")
async def receive(source: str, request: Request, x_signature: str = Header(default=""), x_timestamp: str = Header(default="")):
    secret = os.environ.get("WEBHOOK_SECRET")
    if not secret:
        raise HTTPException(status_code=500, detail="WEBHOOK_SECRET is not set")
    body = await request.body()
    if not x_timestamp.isdigit() or abs(time.time() - int(x_timestamp)) > MAX_AGE:
        raise HTTPException(status_code=401, detail="stale or missing timestamp")
    if not hmac.compare_digest(sign(secret, x_timestamp, body), x_signature):
        raise HTTPException(status_code=401, detail="bad signature")
    event = normalise(source, json.loads(body))
    if event["event_id"] in SEEN:
        return {"status": "duplicate", "event_id": event["event_id"]}
    SEEN.add(event["event_id"])
    EVENTS.append(event)
    return {"status": "accepted", "event": event}


@app.get("/events")
def events():
    return EVENTS
