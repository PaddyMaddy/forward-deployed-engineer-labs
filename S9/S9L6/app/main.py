"""Secured ticket API: OAuth2 password flow issuing JWTs with scopes, a Redis deny-list for logout, and API keys.

    JWT_SECRET=<long random value> fastapi dev app/main.py     ->  /docs has an Authorize button
"""
from __future__ import annotations

import os
from datetime import UTC, datetime
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException, Security, status
from fastapi.security import APIKeyHeader, OAuth2PasswordBearer, OAuth2PasswordRequestForm, SecurityScopes
from pydantic import BaseModel

from app import security
from app.security import User

app = FastAPI(title="PaddyMaddy Ticket API (secured)", version="3.0.0")
oauth2 = OAuth2PasswordBearer(tokenUrl="/v1/auth/token", scopes=security.SCOPES)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
USERS = security.demo_users()
API_KEYS = security.ApiKeyStore()
TICKETS = [{"id": 1001, "title": "VPN drops every 10 minutes", "priority": "P2"},
           {"id": 1002, "title": "Laptop battery swelling", "priority": "P1"}]
_redis = None


def get_redis():
    global _redis
    if _redis is None:
        if os.getenv("REDIS_URL"):
            import redis
            _redis = redis.Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
        else:
            import fakeredis
            _redis = fakeredis.FakeRedis(decode_responses=True)
    return _redis


Redis = Annotated[object, Depends(get_redis)]


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


def unauthorized(detail: str, scopes: SecurityScopes | None = None) -> HTTPException:
    value = f'Bearer scope="{scopes.scope_str}"' if scopes and scopes.scopes else "Bearer"
    return HTTPException(status.HTTP_401_UNAUTHORIZED, detail, headers={"WWW-Authenticate": value})


def current_claims(scopes: SecurityScopes, token: Annotated[str, Depends(oauth2)], r: Redis) -> dict:
    try:
        claims = security.decode_token(token)
    except jwt.ExpiredSignatureError:
        raise unauthorized("Token expired", scopes) from None
    except jwt.InvalidTokenError:
        raise unauthorized("Invalid token", scopes) from None
    if r.exists(f"revoked:{claims['jti']}"):
        raise unauthorized("Token revoked", scopes)
    granted = set(claims.get("scope", "").split())
    if missing := [s for s in scopes.scopes if s not in granted]:
        raise HTTPException(status.HTTP_403_FORBIDDEN, f"Missing scope: {' '.join(missing)}")
    return claims


@app.post("/v1/auth/token", response_model=Token, tags=["auth"])
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]) -> Token:
    user = security.authenticate(USERS, form.username, form.password)
    if user is None:
        raise unauthorized("Incorrect username or password")
    asked = form.scopes or user.scopes
    if not set(asked) <= set(user.scopes):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Requested scope not allowed for this user")
    return Token(access_token=security.create_access_token(user, asked), expires_in=security.TOKEN_MINUTES * 60)


@app.post("/v1/auth/logout", status_code=204, tags=["auth"])
def logout(claims: Annotated[dict, Security(current_claims)], r: Redis) -> None:
    ttl = max(1, int(claims["exp"] - datetime.now(UTC).timestamp()))
    r.set(f"revoked:{claims['jti']}", "1", ex=ttl)             # kept only as long as the token could be used


@app.get("/v1/me", tags=["auth"])
def me(claims: Annotated[dict, Security(current_claims)]) -> dict:
    u: User = USERS[claims["sub"]]
    return {"username": u.username, "full_name": u.full_name, "scopes": claims["scope"].split()}


@app.get("/v1/tickets", tags=["tickets"])
def list_tickets(claims: Annotated[dict, Security(current_claims, scopes=["tickets:read"])]) -> list[dict]:
    return TICKETS


@app.post("/v1/tickets", status_code=201, tags=["tickets"])
def create_ticket(item: dict, claims: Annotated[dict, Security(current_claims, scopes=["tickets:write"])]) -> dict:
    t = {"id": 1000 + len(TICKETS) + 1, "title": str(item.get("title", ""))[:200], "priority": "P3", "created_by": claims["sub"]}
    TICKETS.append(t)
    return t


@app.delete("/v1/tickets/{ticket_id}", status_code=204, tags=["tickets"])
def delete_ticket(ticket_id: int, claims: Annotated[dict, Security(current_claims, scopes=["admin"])]) -> None:
    TICKETS[:] = [t for t in TICKETS if t["id"] != ticket_id]


def api_client(key: Annotated[str | None, Depends(api_key_header)]) -> dict:
    entry = API_KEYS.verify(key) if key else None
    if entry is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or missing API key", headers={"WWW-Authenticate": "ApiKey"})
    return entry


@app.get("/v1/integrations/tickets", tags=["integrations"])
def integration_feed(client: Annotated[dict, Depends(api_client)]) -> dict:
    """For machine clients (a monitoring tool, a ServiceNow integration): API key instead of a user login."""
    return {"client": client["client"], "tickets": [t["id"] for t in TICKETS]}


@app.post("/v1/admin/api-keys", status_code=201, tags=["integrations"])
def issue_key(body: dict, claims: Annotated[dict, Security(current_claims, scopes=["admin"])]) -> dict:
    return {"api_key": API_KEYS.issue(str(body.get("client", "unnamed")), ["tickets:read"]), "note": "Shown once. Store it in a secret manager."}
