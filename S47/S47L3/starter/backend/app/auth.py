"""Microsoft Entra ID access-token validation (multi-tenant API).

The Next.js app signs the user in with MSAL and calls this API with `Authorization: Bearer <access token>` for the
scope api://knowledge-copilot/Copilot.Ask. Here we check, in order: signature (Entra signing keys, JWKS), expiry,
audience, issuer == the token's own tenant, tenant is onboarded, scope, then map group object IDs to app groups.
Set "requestedAccessTokenVersion": 2 in the API app registration manifest so tokens use the v2.0 issuer.
"""
from __future__ import annotations

import json
from pathlib import Path

import jwt
from fastapi import HTTPException
from jwt import PyJWKClient

from .models import Principal

CONFIG = Path(__file__).resolve().parents[2] / "config" / "tenants.json"
JWKS_URL = "https://login.microsoftonline.com/common/discovery/v2.0/keys"


def _deny(status: int, msg: str) -> HTTPException:
    return HTTPException(status, msg, headers={"WWW-Authenticate": f'Bearer error="invalid_token", error_description="{msg}"'}
                         if status == 401 else None)


class EntraTokenVerifier:
    def __init__(self, config_path: Path = CONFIG, jwks_client=None, leeway: int = 60):
        cfg = json.loads(Path(config_path).read_text(encoding="utf-8"))
        self.audience, self.scope, self.tenants = cfg["audience"], cfg["required_scope"], cfg["tenants"]
        self.jwks = jwks_client or PyJWKClient(JWKS_URL, cache_keys=True)
        self.leeway = leeway

    def verify(self, token: str) -> Principal:
        try:
            key = self.jwks.get_signing_key_from_jwt(token).key
            claims = jwt.decode(token, key, algorithms=["RS256"], audience=self.audience, leeway=self.leeway,
                                options={"require": ["exp", "iat", "iss", "aud", "tid", "oid"]})
        except jwt.ExpiredSignatureError:
            raise _deny(401, "token expired")
        except jwt.InvalidTokenError as e:
            raise _deny(401, f"invalid token: {type(e).__name__}")
        tid = claims["tid"]
        tenant = self.tenants.get(tid)
        if tenant is None:
            raise _deny(403, "tenant not onboarded")
        if claims["iss"] != f"https://login.microsoftonline.com/{tid}/v2.0":
            raise _deny(401, "issuer does not match the token's tenant")
        if self.scope not in claims.get("scp", "").split():
            raise _deny(403, f"missing scope {self.scope}")
        if "groups" in claims.get("_claim_names", {}):
            raise _deny(403, "group overage: resolve the user's groups with Microsoft Graph (or use app roles)")
        groups = sorted({tenant["groups"][g] for g in claims.get("groups", []) if g in tenant["groups"]})
        return Principal(user=claims.get("preferred_username") or claims["oid"], tenant=tenant["name"],
                         groups=groups, roles=claims.get("roles", []))
