"""AI assist backend: OAuth2/JWT with scopes, per-user rate limits, idempotent requests, cached answers,
streamed answers (SSE), input/output guards and an audit trail written in the background.

    JWT_SECRET=<long random value> uvicorn app.main:app --port 8000      ->  http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import AsyncIterable
from datetime import UTC, datetime
from typing import Annotated

import jwt
from fastapi import BackgroundTasks, Depends, FastAPI, Header, HTTPException, Request, Response, Security
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm, SecurityScopes
from fastapi.sse import EventSourceResponse, ServerSentEvent
from langchain_core.runnables import Runnable
from pydantic import BaseModel, Field

from app import guard, idempotency, llm, security
from app.config import get_settings
from app.ratelimit import RateLimit
from app.redis_client import get_redis

app = FastAPI(title="PaddyMaddy AI Assist API", version="1.0.0",
              description="Summarizes service-desk tickets with an LLM. Log in at /v1/auth/token, then use Authorize.")
oauth2 = OAuth2PasswordBearer(tokenUrl="/v1/auth/token", scopes=security.SCOPES)
USERS = security.demo_users()
_chain: Runnable | None = None


def get_chain() -> Runnable:
    global _chain
    if _chain is None:
        _chain = llm.build_chain(get_settings())
    return _chain


Redis = Annotated[object, Depends(get_redis)]
Chain = Annotated[Runnable, Depends(get_chain)]


async def principal(request: Request, scopes: SecurityScopes, token: Annotated[str, Depends(oauth2)], r: Redis) -> dict:
    try:
        claims = security.decode_token(token)
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token", headers={"WWW-Authenticate": "Bearer"}) from None
    if await r.exists(f"revoked:{claims['jti']}"):
        raise HTTPException(401, "Token revoked", headers={"WWW-Authenticate": "Bearer"})
    if missing := [s for s in scopes.scopes if s not in claims.get("scope", "").split()]:
        raise HTTPException(403, f"Missing scope: {' '.join(missing)}")
    request.state.principal = claims["sub"]                    # the rate limiter counts per user
    return claims


Assistant = Annotated[dict, Security(principal, scopes=["assist:use"])]
Admin = Annotated[dict, Security(principal, scopes=["admin"])]
_assist_limit = RateLimit(limit=10, window_s=60, name="assist")


async def assist_limit(request: Request, response: Response, claims: Assistant) -> None:
    """Runs after authentication (it depends on it), so the limit is counted per user, not per IP address."""
    await _assist_limit(request, response)


limit = Depends(assist_limit)


class AssistIn(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    description: str = Field(default="", max_length=4000)


class AssistOut(BaseModel):
    summary: str
    cached: bool


async def audit(r, user: str, action: str, detail: dict) -> None:
    entry = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "user": user, "action": action, **detail}
    await r.lpush("audit", json.dumps(entry))
    await r.ltrim("audit", 0, 999)


def prepared(body: AssistIn) -> dict:
    data = {"title": guard.clean_input(body.title), "description": guard.clean_input(body.description)}
    if guard.looks_like_injection(data["title"] + " " + data["description"]):
        raise HTTPException(422, "Request refused by the input guard")
    return data


@app.post("/v1/auth/token", tags=["auth"])
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]) -> dict:
    user = security.authenticate(USERS, form.username, form.password)
    if user is None:
        raise HTTPException(401, "Incorrect username or password", headers={"WWW-Authenticate": "Bearer"})
    return {"access_token": security.create_access_token(user, user.scopes), "token_type": "bearer",
            "expires_in": security.TOKEN_MINUTES * 60}


@app.post("/v1/auth/logout", status_code=204, tags=["auth"])
async def logout(claims: Annotated[dict, Security(principal)], r: Redis) -> None:
    await r.set(f"revoked:{claims['jti']}", "1", ex=max(1, int(claims["exp"] - datetime.now(UTC).timestamp())))


@app.post("/v1/assist", response_model=AssistOut, dependencies=[limit], tags=["assist"])
async def assist(body: AssistIn, claims: Assistant, r: Redis, chain: Chain, background: BackgroundTasks,
                 response: Response, idempotency_key: Annotated[str, Header()]) -> Response:
    data = prepared(body)

    async def handler() -> tuple[int, dict]:
        key = "answer:" + hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
        if cached := await r.get(key):
            return 200, {"summary": cached, "cached": True}
        text = await chain.ainvoke(data)
        if not guard.valid_output(text):
            raise HTTPException(502, "The model's answer failed the output check")
        await r.set(key, text, ex=3600)
        return 200, {"summary": text, "cached": False}

    out = await idempotency.run_once(r, f"assist:{claims['sub']}", idempotency_key, data, handler)
    out.headers.update({k: v for k, v in response.headers.items() if k.startswith("ratelimit")})
    background.add_task(audit, r, claims["sub"], "assist", {"title": data["title"][:60]})
    out.background = background
    return out


@app.post("/v1/assist/stream", response_class=EventSourceResponse, dependencies=[limit], tags=["assist"])
async def assist_stream(body: AssistIn, claims: Assistant, r: Redis, chain: Chain) -> AsyncIterable[ServerSentEvent]:
    data = prepared(body)
    text = ""
    async for token in chain.astream(data):
        if token:                                               # skip empty chunks some models send at the end
            text += token
            yield ServerSentEvent(data={"token": token}, event="token")
    yield ServerSentEvent(data={"valid": guard.valid_output(text)}, event="done")
    await audit(r, claims["sub"], "assist_stream", {"title": data["title"][:60]})


@app.get("/v1/admin/audit", tags=["admin"])
async def audit_log(claims: Admin, r: Redis, n: int = 20) -> list[dict]:
    return [json.loads(x) for x in await r.lrange("audit", 0, max(0, min(n, 100) - 1))]


@app.get("/health", tags=["ops"])
def health() -> dict:
    return {"status": "ok", "llm_provider": get_settings().llm_provider}
