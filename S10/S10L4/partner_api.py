"""Mock partner CRM API (sample): behaves like a typical third-party SaaS API seen from outside.

- OAuth 2.0 client credentials:  POST /oauth/token  -> short-lived bearer token
- v2 cursor pagination:          GET /v2/customers?limit=10&cursor=...  (+ Link: <...>; rel="next")
- v1 offset pagination:          GET /v1/customers?page=1&per_page=10   (deprecated: Deprecation + Sunset headers)
- Rate limit per client:         token bucket; 429 + Retry-After + X-RateLimit-* headers
- Secret rotation (admin):       POST /admin/clients/{id}/secrets, DELETE /admin/clients/{id}/secrets/{secret_id}

Run:  uvicorn partner_api:app --port 9010
"""
from __future__ import annotations

import base64
import json
import math
import os
import secrets
import threading
import time
from pathlib import Path

from fastapi import FastAPI, Form, Header, HTTPException, Request, Response

CUSTOMERS = json.loads((Path(__file__).parent / "data" / "customers.json").read_text(encoding="utf-8"))
CLIENT_ID = "paddymaddy-integration"
ADMIN_TOKEN = os.getenv("PARTNER_ADMIN_TOKEN", "sample-admin-practice")
LIMITS = {"capacity": 5.0, "per_second": 5.0}   # 5 requests burst, refilled at 5 per second
TOKEN_TTL = {"seconds": 300}
BREAKING = {"rename_email": False}             # practice switch: the provider ships a breaking change
SUNSET_V1 = "Sat, 01 May 2027 00:00:00 GMT"

app = FastAPI(title="Partner CRM API (mock, sample data)", version="2.4.0")
_lock = threading.Lock()
STATE: dict = {}


def reset() -> None:
    with _lock:
        STATE.clear()
        STATE.update(secrets={CLIENT_ID: {"sec_1": os.getenv("PARTNER_CLIENT_SECRET", "sample-secret-v1")}},
                     tokens={}, buckets={}, next_secret=2)


reset()


def _bucket_take(client: str) -> tuple[bool, float, int]:
    """Token bucket. Returns (allowed, seconds until a token is free, tokens left)."""
    now = time.monotonic()
    with _lock:
        tokens, last = STATE["buckets"].get(client, (LIMITS["capacity"], now))
        tokens = min(LIMITS["capacity"], tokens + (now - last) * LIMITS["per_second"])
        if tokens >= 1:
            STATE["buckets"][client] = (tokens - 1, now)
            return True, 0.0, int(tokens - 1)
        STATE["buckets"][client] = (tokens, now)
        return False, (1 - tokens) / LIMITS["per_second"], 0


def _auth(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "missing bearer token", headers={"WWW-Authenticate": "Bearer"})
    with _lock:
        tok = STATE["tokens"].get(authorization[7:])
    if not tok or tok["exp"] < time.time():
        raise HTTPException(401, "invalid or expired token", headers={"WWW-Authenticate": 'Bearer error="invalid_token"'})
    if tok["secret_id"] not in STATE["secrets"].get(tok["client"], {}):
        raise HTTPException(401, "token was issued with a revoked secret", headers={"WWW-Authenticate": 'Bearer error="invalid_token"'})
    ok, wait, left = _bucket_take(tok["client"])
    if not ok:
        raise HTTPException(429, "rate limit exceeded", headers={
            "Retry-After": str(max(1, math.ceil(wait))), "X-RateLimit-Limit": str(int(LIMITS["capacity"])), "X-RateLimit-Remaining": "0"})
    return tok["client"]


def _public(c: dict) -> dict:
    c = {**c, "segment": "smb" if c["tier"] != "enterprise" else "enterprise"}   # a field the contract does not list
    if BREAKING["rename_email"]:
        c["email_address"] = c.pop("email")
    return c


@app.post("/oauth/token")
def token(grant_type: str = Form(...), client_id: str = Form(...), client_secret: str = Form(...)):
    if grant_type != "client_credentials":
        raise HTTPException(400, "unsupported_grant_type")
    match = [sid for sid, s in STATE["secrets"].get(client_id, {}).items() if secrets.compare_digest(s, client_secret)]
    if not match:
        raise HTTPException(401, "invalid_client")
    access = secrets.token_urlsafe(24)
    with _lock:
        STATE["tokens"][access] = {"client": client_id, "secret_id": match[0], "exp": time.time() + TOKEN_TTL["seconds"]}
    return {"access_token": access, "token_type": "Bearer", "expires_in": TOKEN_TTL["seconds"]}


@app.get("/v2/customers")
def list_v2(request: Request, response: Response, limit: int = 10, cursor: str | None = None,
            authorization: str | None = Header(default=None)):
    _auth(authorization)
    limit = max(1, min(limit, 50))
    start = 0
    if cursor:
        last_id = base64.urlsafe_b64decode(cursor.encode()).decode()
        start = next(i for i, c in enumerate(CUSTOMERS) if c["id"] == last_id) + 1
    page = CUSTOMERS[start:start + limit]
    more = start + limit < len(CUSTOMERS)
    nxt = base64.urlsafe_b64encode(page[-1]["id"].encode()).decode() if (page and more) else None
    if nxt:
        response.headers["Link"] = f'<{request.url.include_query_params(cursor=nxt, limit=limit)}>; rel="next"'
    return {"data": [_public(c) for c in page], "next_cursor": nxt}


@app.get("/v1/customers")
def list_v1(response: Response, page: int = 1, per_page: int = 10, authorization: str | None = Header(default=None)):
    _auth(authorization)
    response.headers["Deprecation"] = "@1793491200"                   # RFC 9745: deprecated since 2026-11-01
    response.headers["Sunset"] = SUNSET_V1                             # RFC 8594: switched off on this date
    response.headers["Link"] = '</v2/customers>; rel="successor-version"'
    s = (page - 1) * per_page
    return {"customers": [_public(c) for c in CUSTOMERS[s:s + per_page]], "page": page, "per_page": per_page, "total": len(CUSTOMERS)}


def _admin(x_admin_token: str | None) -> None:
    if not x_admin_token or not secrets.compare_digest(x_admin_token, ADMIN_TOKEN):
        raise HTTPException(403, "admin token required")


@app.post("/admin/clients/{client_id}/secrets", status_code=201)
def add_secret(client_id: str, x_admin_token: str | None = Header(default=None)):
    _admin(x_admin_token)
    with _lock:
        sid = f"sec_{STATE['next_secret']}"
        STATE["next_secret"] += 1
        STATE["secrets"].setdefault(client_id, {})[sid] = secrets.token_urlsafe(32)
        return {"secret_id": sid, "client_secret": STATE["secrets"][client_id][sid], "active_secrets": sorted(STATE["secrets"][client_id])}


@app.delete("/admin/clients/{client_id}/secrets/{secret_id}")
def revoke_secret(client_id: str, secret_id: str, x_admin_token: str | None = Header(default=None)):
    _admin(x_admin_token)
    with _lock:
        if STATE["secrets"].get(client_id, {}).pop(secret_id, None) is None:
            raise HTTPException(404, "no such secret")
        return {"revoked": secret_id, "active_secrets": sorted(STATE["secrets"][client_id])}
