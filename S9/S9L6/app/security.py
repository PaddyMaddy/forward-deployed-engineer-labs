"""Authentication and authorisation building blocks.

- Passwords: Argon2id hashes (pwdlib), never stored or logged in clear text.
- Access tokens: short-lived JWTs (PyJWT, HS256) with sub, scopes, iss, aud, iat, exp and a unique jti.
- Logout: the token's jti goes on a Redis deny-list until the token would have expired anyway.
- Machine clients: API keys `pmk_<id>_<secret>`; only a SHA-256 hash of the secret is stored, compared in constant time.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import uuid
import warnings
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

ISSUER, AUDIENCE, ALGORITHM = "https://auth.paddymaddy.com", "ticket-api", "HS256"
TOKEN_MINUTES = 15
SCOPES = {"tickets:read": "Read tickets", "tickets:write": "Create and change tickets", "admin": "Delete tickets, manage keys"}
password_hash = PasswordHash.recommended()                     # Argon2id with current recommended parameters


def jwt_secret() -> str:
    s = os.getenv("JWT_SECRET")
    if not s:                                                   # local runs only: a random secret per process
        warnings.warn("JWT_SECRET not set: using a random one (tokens die with the process)", stacklevel=2)
        s = os.environ["JWT_SECRET"] = secrets.token_urlsafe(48)
    return s


@dataclass
class User:
    username: str
    full_name: str
    hashed_password: str
    scopes: list[str]
    disabled: bool = False


def demo_users() -> dict[str, User]:
    """Sample accounts for the lab (passwords given in the README). A real service reads users from its database or IdP."""
    return {
        "paddy": User("paddy", "Paddy", password_hash.hash("Paddy 2026 demo"), ["tickets:read", "tickets:write", "admin"]),
        "maddy": User("maddy", "Maddy", password_hash.hash("Maddy 2026 demo"), ["tickets:read", "tickets:write"]),
        "viewer": User("viewer", "Read-only (sample)", password_hash.hash("Viewer 2026 demo"), ["tickets:read"]),
    }


def authenticate(users: dict[str, User], username: str, password: str) -> User | None:
    user = users.get(username)
    if user is None:
        password_hash.hash(password)                            # same work either way: no timing hint that a user exists
        return None
    if not password_hash.verify(password, user.hashed_password) or user.disabled:
        return None
    return user


def create_access_token(user: User, scopes: list[str], minutes: int = TOKEN_MINUTES, now: datetime | None = None) -> str:
    now = now or datetime.now(UTC)
    claims = {"sub": user.username, "scope": " ".join(scopes), "iss": ISSUER, "aud": AUDIENCE,
              "iat": now, "exp": now + timedelta(minutes=minutes), "jti": uuid.uuid4().hex}
    return jwt.encode(claims, jwt_secret(), algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    """Raises jwt.InvalidTokenError (expired, wrong signature, audience or issuer, missing claims)."""
    return jwt.decode(token, jwt_secret(), algorithms=[ALGORITHM], audience=AUDIENCE, issuer=ISSUER,
                      options={"require": ["exp", "iat", "sub", "jti"]})


@dataclass
class ApiKeyStore:
    """key id -> (sha256 of the secret, client name, scopes, revoked)."""
    keys: dict[str, dict] = field(default_factory=dict)

    def issue(self, client: str, scopes: list[str]) -> str:
        key_id, secret = secrets.token_hex(4), secrets.token_urlsafe(24)
        self.keys[key_id] = {"hash": hashlib.sha256(secret.encode()).hexdigest(), "client": client, "scopes": scopes, "revoked": False}
        return f"pmk_{key_id}_{secret}"                        # shown once; store it in the client's secret manager

    def verify(self, presented: str) -> dict | None:
        try:
            prefix, key_id, secret = presented.split("_", 2)
        except ValueError:
            return None
        entry = self.keys.get(key_id)
        if prefix != "pmk" or entry is None or entry["revoked"]:
            return None
        ok = hmac.compare_digest(entry["hash"], hashlib.sha256(secret.encode()).hexdigest())
        return entry if ok else None
