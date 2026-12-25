"""FastAPI service exposing service-desk KPIs from PostgreSQL, cached in Redis.

    uvicorn analytics.api:app --port 8000        (DATABASE_URL required; REDIS_URL optional: in-memory cache otherwise)
"""
from __future__ import annotations

import json
import os
from collections.abc import Iterator
from datetime import UTC, datetime
from decimal import Decimal
from typing import Annotated

from fastapi import Depends, FastAPI, Query, Response
from pydantic import BaseModel
from sqlalchemy import Connection, Engine, create_engine, text

from analytics import queries


class BacklogRow(BaseModel):
    priority: str
    open_tickets: int
    avg_age_hours: Decimal


class SlaRow(BaseModel):
    team: str
    tickets: int
    breached: int
    breach_pct: Decimal


class MttrRow(BaseModel):
    category: str
    resolved: int
    mttr_hours: Decimal
    p90_hours: Decimal


class TopCustomer(BaseModel):
    name: str
    tickets: int
    rank: int


app = FastAPI(title="PaddyMaddy service-desk analytics", version="1.0.0")
_engine: Engine | None = None
_cache = None


def engine() -> Engine:
    global _engine
    if _engine is None:
        url = os.environ["DATABASE_URL"].replace("postgresql://", "postgresql+psycopg://", 1)
        _engine = create_engine(url, pool_size=5, max_overflow=5, pool_pre_ping=True)
    return _engine


def get_conn() -> Iterator[Connection]:
    with engine().connect() as conn:
        yield conn


def get_cache():
    global _cache
    if _cache is None:
        if os.getenv("REDIS_URL"):
            import redis
            _cache = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
        else:
            import fakeredis
            _cache = fakeredis.FakeRedis(decode_responses=True)
    return _cache


Conn = Annotated[Connection, Depends(get_conn)]
Cache = Annotated[object, Depends(get_cache)]
AsOf = Annotated[datetime | None, Query(description="Point in time for the KPI (default: now, UTC)")]


def cached_rows(conn: Connection, cache, response: Response, name: str, sql: str, params: dict, ttl: int = 60) -> list[dict]:
    """Cache-aside: the key is the KPI name plus its parameters; results live for `ttl` seconds."""
    key = f"kpi:{name}:" + json.dumps(params, default=str, sort_keys=True)
    hit = cache.get(key)
    if hit is not None:
        response.headers["X-Cache"] = "HIT"
        return json.loads(hit)
    rows = [dict(r._mapping) for r in conn.execute(text(sql), params)]
    cache.set(key, json.dumps(rows, default=str), ex=ttl)
    response.headers["X-Cache"] = "MISS"
    return rows


@app.get("/health")
def health(conn: Conn) -> dict:
    return {"status": "ok", "database": conn.execute(text("SELECT current_setting('server_version')")).scalar_one()}


@app.get("/kpis/backlog", response_model=list[BacklogRow])
def backlog(conn: Conn, cache: Cache, response: Response, as_of: AsOf = None):
    return cached_rows(conn, cache, response, "backlog", queries.BACKLOG, {"as_of": as_of or datetime.now(UTC)})


@app.get("/kpis/sla", response_model=list[SlaRow])
def sla(conn: Conn, cache: Cache, response: Response, as_of: AsOf = None, days: Annotated[int, Query(ge=1, le=365)] = 30):
    return cached_rows(conn, cache, response, "sla", queries.SLA_BY_TEAM, {"as_of": as_of or datetime.now(UTC), "days": days})


@app.get("/kpis/mttr", response_model=list[MttrRow])
def mttr(conn: Conn, cache: Cache, response: Response):
    return cached_rows(conn, cache, response, "mttr", queries.MTTR, {})


@app.get("/customers/top", response_model=list[TopCustomer])
def top_customers(conn: Conn, cache: Cache, response: Response, as_of: AsOf = None,
                  days: Annotated[int, Query(ge=1, le=365)] = 30, limit: Annotated[int, Query(ge=1, le=50)] = 5):
    return cached_rows(conn, cache, response, "top_customers", queries.TOP_CUSTOMERS,
                       {"as_of": as_of or datetime.now(UTC), "days": days, "limit": limit})
