"""Show the sign-in rules without a tenant: issue test tokens with a local RSA key (standing in for Entra ID's signing
key) and call the API as different users.   python -m assistant.try_sso"""
from __future__ import annotations

import time
import uuid

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from . import auth
from .app import app

PRIVATE = rsa.generate_private_key(public_exponent=65537, key_size=2048)


class LocalKeys:
    def key_for(self, token):
        return PRIVATE.public_key()


def token(roles: list[str], aud: str = auth.AUDIENCE, exp_in: int = 3600, name: str = "Maddy") -> str:
    now = int(time.time())
    claims = {"iss": auth.ISSUER, "aud": aud, "oid": str(uuid.uuid4()), "name": name, "roles": roles, "iat": now, "nbf": now, "exp": now + exp_in}
    return jwt.encode(claims, PRIVATE, algorithm="RS256", headers={"kid": "local-test-key"})


def client() -> TestClient:
    auth.keys["source"] = LocalKeys()
    return TestClient(app)


if __name__ == "__main__":
    c = client()
    cases = [("no token", None, "get"), ("reader asks", token(["Catalog.Reader"]), "get"), ("reader drafts", token(["Catalog.Reader"]), "post"),
             ("editor drafts", token(["Catalog.Editor"], name="Paddy"), "post"), ("wrong audience", token(["Catalog.Reader"], aud="api://other-app"), "get"),
             ("expired token", token(["Catalog.Reader"], exp_in=-60), "get")]
    for label, tok, kind in cases:
        h = {"Authorization": f"Bearer {tok}"} if tok else {}
        r = c.get("/ask", params={"q": "Which is the cheapest mug?"}, headers=h) if kind == "get" else c.post("/items/5/draft", headers=h)
        body = r.json()
        print(f"{label:<15} {r.status_code}  {body.get('answer') or body.get('draft') or body.get('detail')}")
