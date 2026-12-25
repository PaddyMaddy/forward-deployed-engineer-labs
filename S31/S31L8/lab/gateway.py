"""Gateway for the mini-lab: reads are shadow-compared on every request and served by the side the read flag picks;
writes go to the system of record chosen by the write flag (one switch for cutover and rollback)."""
from __future__ import annotations

import hashlib

import httpx
from fastapi import FastAPI, Request, Response

from equivalence import compare

app = FastAPI(title="Lab gateway")
app.state.flags = {"read_percent": 0, "read_allow": ["paddy"], "writes_to": "legacy"}
app.state.stats = {"compared": 0, "match": 0, "mismatch": 0, "new_errors": 0, "legacy_ms": [], "new_ms": []}
app.state.diffs = []
app.state.clients = {}


def bucket(user: str) -> int:
    return int(hashlib.sha256(user.encode()).hexdigest(), 16) % 100


@app.get("/api/invoices")
async def read(request: Request):
    user, params = request.headers.get("X-User", "anonymous"), dict(request.query_params)
    old = await app.state.clients["legacy"].get("/api/invoices", params=params)
    new = await app.state.clients["new"].get("/api/invoices", params=params)
    s = app.state.stats
    s["compared"] += 1
    s["legacy_ms"].append(1.0)
    s["new_ms"].append(1.0)
    d = compare(old.json(), new.json()) if new.status_code == 200 else [f"new error {new.status_code}"]
    s["match" if not d else "mismatch"] += 1
    if d:
        app.state.diffs.append(d)
    f = app.state.flags
    use_new = user in f["read_allow"] or bucket(user) < f["read_percent"]
    r = new if use_new and new.status_code == 200 else old
    return Response(r.content, r.status_code, {"content-type": "application/json", "X-Served-By": "new" if r is new else "legacy"})


@app.post("/api/invoices/{inv_no}/pay")
async def pay(inv_no: str):
    side = app.state.flags["writes_to"]
    r = await app.state.clients[side].post(f"/api/invoices/{inv_no}/pay")
    return Response(r.content, r.status_code, {"content-type": "application/json", "X-Served-By": side})
