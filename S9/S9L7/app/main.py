"""Production behaviours for the ticket API: rate limits, idempotent creates, timeouts with retries, cached search.

    uvicorn app.kb_service:app --port 8001 &      KB_URL=http://127.0.0.1:8001 uvicorn app.main:app --port 8000
"""
from __future__ import annotations

import json
import os
import random
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException, Response
from pydantic import BaseModel, Field

from app import idempotency, upstream
from app.ratelimit import RateLimit
from app.redis_client import get_redis

app = FastAPI(title="PaddyMaddy Ticket API (production behaviours)", version="3.1.0")
TICKETS: dict[int, dict] = {}
KB_TTL = 300


class TicketIn(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    requester: str = Field(pattern=r"^[^@\s]+@[^@\s]+$")


_http: httpx.AsyncClient | None = None


def get_http() -> httpx.AsyncClient:
    global _http
    if _http is None:
        _http = httpx.AsyncClient(base_url=os.getenv("KB_URL", "http://127.0.0.1:8001"),
                                  timeout=httpx.Timeout(3.0, connect=1.0))
    return _http


Http = Annotated[httpx.AsyncClient, Depends(get_http)]
Redis = Annotated[object, Depends(get_redis)]


@app.post("/v1/tickets", status_code=201, dependencies=[Depends(RateLimit(limit=5, window_s=60, name="create"))])
async def create_ticket(body: TicketIn, r: Redis, idempotency_key: Annotated[str, Header()], response: Response) -> Response:
    async def handler() -> tuple[int, dict]:
        tid = 1001 + len(TICKETS)
        TICKETS[tid] = {"id": tid, **body.model_dump()}
        return 201, TICKETS[tid]
    out = await idempotency.run_once(r, "tickets", idempotency_key, body.model_dump(), handler)
    out.headers.update({k: v for k, v in response.headers.items() if k.startswith("ratelimit")})   # from RateLimit
    return out


@app.get("/v1/kb/search", dependencies=[Depends(RateLimit(limit=30, window_s=60, name="search"))])
async def kb_search(q: str, r: Redis, http: Http, response: Response) -> dict:
    version = await r.get("kb:version") or "0"
    key = f"kb:v{version}:search:{q.lower().strip()}"           # bumping kb:version invalidates every cached search
    if cached := await r.get(key):
        response.headers["X-Cache"] = "HIT"
        return json.loads(cached)
    try:
        data = await upstream.get_json(http, "/search", {"q": q}, attempts=3, deadline_s=float(os.getenv("KB_DEADLINE_S", "5")))
    except TimeoutError:
        raise HTTPException(504, "Knowledge base did not answer in time") from None
    except httpx.HTTPError:
        raise HTTPException(502, "Knowledge base unavailable") from None
    await r.set(key, json.dumps(data), ex=KB_TTL + random.randint(0, 30))     # TTL jitter: no synchronized expiry
    response.headers["X-Cache"] = "MISS"
    return data


@app.post("/v1/kb/articles-changed", status_code=204)
async def kb_changed(r: Redis) -> None:
    """Called when a KB article is edited: one INCR invalidates all cached searches (old keys expire on their own)."""
    await r.incr("kb:version")
