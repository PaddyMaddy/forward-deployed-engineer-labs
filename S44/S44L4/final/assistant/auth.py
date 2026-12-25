"""Microsoft Entra ID sign-in for the catalogue assistant API: validate the access token and check app roles.

Tokens are issued by Entra ID for the app registration "eshop-catalog-assistant" (Application ID URI below).
Validation: RS256 signature against the tenant's signing keys (JWKS), issuer, audience, expiry, and the roles claim.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

TENANT = os.getenv("ENTRA_TENANT_ID", "00000000-0000-0000-0000-000000000000")
AUDIENCE = os.getenv("ENTRA_AUDIENCE", "api://eshop-catalog-assistant")
ISSUER = f"https://login.microsoftonline.com/{TENANT}/v2.0"
JWKS_URL = f"https://login.microsoftonline.com/{TENANT}/discovery/v2.0/keys"
bearer = HTTPBearer(auto_error=False)


@dataclass
class User:
    name: str
    oid: str
    roles: list[str]


class KeySource:
    """Where signing keys come from: Entra ID's JWKS endpoint (cached by PyJWKClient). Tests replace it."""

    def __init__(self, url: str = JWKS_URL):
        self.client = jwt.PyJWKClient(url, cache_keys=True)

    def key_for(self, token: str):
        return self.client.get_signing_key_from_jwt(token).key


keys: dict = {"source": None}


def key_source() -> KeySource:
    if keys["source"] is None:
        keys["source"] = KeySource()
    return keys["source"]


def current_user(cred: HTTPAuthorizationCredentials | None = Depends(bearer)) -> User:
    if cred is None:
        raise HTTPException(401, "sign in required", headers={"WWW-Authenticate": "Bearer"})
    try:
        claims = jwt.decode(cred.credentials, key_source().key_for(cred.credentials), algorithms=["RS256"],
                            audience=AUDIENCE, issuer=ISSUER, options={"require": ["exp", "iss", "aud", "oid"]})
    except jwt.PyJWTError as e:
        raise HTTPException(401, f"invalid token: {e}", headers={"WWW-Authenticate": "Bearer"})
    return User(claims.get("name", ""), claims["oid"], claims.get("roles", []))


def require_role(role: str):
    def check(user: User = Depends(current_user)) -> User:
        if role not in user.roles:
            raise HTTPException(403, f"app role {role} required")
        return user
    return check
