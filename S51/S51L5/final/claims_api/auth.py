"""Entra ID SSO for the claims API: token validation, app roles -> permissions (RBAC), groups -> tenant, PII masking.

App roles (defined on the API app registration, assigned to groups in Entra ID):
  Claims.Viewer, Claims.Adjuster, Claims.Supervisor, SIU.Investigator
AUTH_MODE=dev accepts X-User / X-Tenant / X-Roles headers for local work only.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

import jwt
from fastapi import HTTPException, Request
from jwt import PyJWKClient
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
PERMISSIONS = {
    "Claims.Viewer": {"read"},
    "Claims.Adjuster": {"read", "intake", "decide", "route"},
    "Claims.Supervisor": {"read", "intake", "decide", "route", "approve_high", "release_siu"},
    "SIU.Investigator": {"read", "route", "release_siu"},
}
HIGH_VALUE_USD = 10_000


class Actor(BaseModel):
    user: str
    tenant: str
    roles: list[str] = []

    @property
    def perms(self) -> set[str]:
        return set().union(*(PERMISSIONS.get(r, set()) for r in self.roles)) if self.roles else set()


def require(a: Actor, perm: str) -> None:
    if perm not in a.perms:
        raise HTTPException(403, f"{a.user} lacks '{perm}' (roles: {', '.join(a.roles) or 'none'})")


class Verifier:
    def __init__(self, jwks=None, cfg_path: Path = ROOT / "config" / "entra.json"):
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        self.aud, self.tid, self.tenant_of_group = cfg["audience"], cfg["tenant_id"], cfg["tenant_groups"]
        self.jwks = jwks or PyJWKClient(f"https://login.microsoftonline.com/{self.tid}/discovery/v2.0/keys")

    def actor(self, token: str) -> Actor:
        try:
            claims = jwt.decode(token, self.jwks.get_signing_key_from_jwt(token).key, algorithms=["RS256"], audience=self.aud,
                                issuer=f"https://login.microsoftonline.com/{self.tid}/v2.0", options={"require": ["exp", "iss", "aud", "oid"]})
        except jwt.InvalidTokenError as e:
            raise HTTPException(401, f"invalid token: {type(e).__name__}")
        tenants = {self.tenant_of_group[g] for g in claims.get("groups", []) if g in self.tenant_of_group}
        if len(tenants) != 1:
            raise HTTPException(403, "user must belong to exactly one claims business unit")
        return Actor(user=claims.get("preferred_username", claims["oid"]), tenant=tenants.pop(), roles=claims.get("roles", []))


def make_actor_dependency(mode: str | None = None, verifier: Verifier | None = None):
    mode = mode or os.getenv("AUTH_MODE", "entra")

    def actor(request: Request) -> Actor:
        h = request.headers
        if mode == "dev":
            return Actor(user=h.get("x-user", "maddy@paddymaddy.com"), tenant=h.get("x-tenant", "pm-retail"),
                         roles=[r for r in h.get("x-roles", "Claims.Adjuster").split(",") if r])
        auth = h.get("authorization", "")
        if not auth.lower().startswith("bearer "):
            raise HTTPException(401, "bearer token required")
        return (verifier or Verifier()).actor(auth[7:])
    return actor


PII = [(re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "<email>"), (re.compile(r"(?:\+1[ .-]?)?(?:\(\d{3}\)\s?|\b\d{3}[ .-]?)\d{3}[ .-]?\d{4}\b"), "<phone>"),
       (re.compile(r"\b([A-HJ-NPR-Z0-9]{3})[A-HJ-NPR-Z0-9]{10}(\d{4})\b"), r"\1**********\2")]


def mask_pii(text: str) -> str:
    for rx, rep in PII:
        text = rx.sub(rep, text)
    return text
