"""Validate Microsoft Entra ID (or Okta) access tokens in a FastAPI API: signature via JWKS, issuer, audience,
lifetime, tenant allow-list, then scopes (delegated) and app roles (authorisation).

Entra ID v2.0:  issuer  https://login.microsoftonline.com/<tenant-id>/v2.0
                jwks    https://login.microsoftonline.com/<tenant-id>/discovery/v2.0/keys
                aud     the API's application (client) ID (set accessTokenAcceptedVersion / requestedAccessTokenVersion = 2)
Okta:           issuer  https://<your-okta-domain>/oauth2/default,  jwks  <issuer>/v1/keys,  aud  api://default
"""
from __future__ import annotations

import os
from dataclasses import dataclass

import jwt
from fastapi import Depends, HTTPException, Request

ALLOWED_ALGS = ["RS256"]          # never accept "none" or HS256 for tokens signed by an identity provider


@dataclass(frozen=True)
class Principal:
    oid: str
    tenant: str
    username: str
    scopes: frozenset[str]
    roles: frozenset[str]
    groups: frozenset[str] = frozenset()     # "groups" claim (group object ids or names), when configured


class TokenValidator:
    def __init__(self, issuer: str, audience: str, jwks_url: str, allowed_tenants: set[str] | None = None,
                 jwks_client: jwt.PyJWKClient | None = None, leeway: int = 60):
        self.issuer, self.audience, self.allowed = issuer, audience, allowed_tenants
        self.jwks = jwks_client or jwt.PyJWKClient(jwks_url, cache_keys=True, lifespan=3600)
        self.leeway = leeway

    def validate(self, token: str) -> Principal:
        try:
            key = self.jwks.get_signing_key_from_jwt(token).key       # picks the key by the token's kid
            c = jwt.decode(token, key, algorithms=ALLOWED_ALGS, audience=self.audience, issuer=self.issuer,
                           leeway=self.leeway, options={"require": ["exp", "nbf", "iat", "iss", "aud", "tid", "oid"]})
        except jwt.ExpiredSignatureError:
            raise HTTPException(401, "token expired", headers={"WWW-Authenticate": 'Bearer error="invalid_token"'})
        except (jwt.InvalidTokenError, jwt.PyJWKClientError) as e:
            raise HTTPException(401, f"invalid token: {type(e).__name__}", headers={"WWW-Authenticate": 'Bearer error="invalid_token"'})
        if self.allowed is not None and c["tid"] not in self.allowed:
            raise HTTPException(401, "tenant not allowed")
        return Principal(c["oid"], c["tid"], c.get("preferred_username", ""), frozenset(c.get("scp", "").split()),
                         frozenset(c.get("roles", [])), frozenset(c.get("groups", [])))


def from_env(allowed_tenants: set[str] | None = None) -> TokenValidator:
    tenant = os.environ["ENTRA_TENANT_ID"]
    return TokenValidator(issuer=os.getenv("TOKEN_ISSUER", f"https://login.microsoftonline.com/{tenant}/v2.0"),
                          audience=os.environ["API_CLIENT_ID"],
                          jwks_url=os.getenv("JWKS_URL", f"https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys"),
                          allowed_tenants=allowed_tenants or {tenant})


def current_principal(request: Request) -> Principal:
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        raise HTTPException(401, "missing bearer token", headers={"WWW-Authenticate": "Bearer"})
    return request.app.state.validator.validate(header[7:])


def require_scope(scope: str):
    def dep(p: Principal = Depends(current_principal)) -> Principal:
        if scope not in p.scopes:
            raise HTTPException(403, f"missing scope {scope}")
        return p
    return dep


def require_role(role: str):
    def dep(p: Principal = Depends(current_principal)) -> Principal:
        if role not in p.roles:
            raise HTTPException(403, f"missing app role {role}")
        return p
    return dep
