"""A stand-in for Microsoft Entra ID in the lab: makes an RSA key at start, publishes a JWKS and issues RS256 access
tokens with app roles. Production uses the real tenant's JWKS; the API code does not change."""
from __future__ import annotations

import json
import time
import uuid

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

ISSUER = "https://login.microsoftonline.com/00000000-0000-0000-0000-000000000000/v2.0"
AUDIENCE = "api://claimpilot"


class MockIdP:
    def __init__(self, kid: str = "lab-key-1"):
        self.kid = kid
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

    def jwks(self) -> dict:
        jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(self.key.public_key()))
        jwk.update({"kid": self.kid, "use": "sig", "alg": "RS256"})
        return {"keys": [jwk]}

    def token(self, roles: list[str], user: str = "dana.kim@cascade-mutual.example.com", audience: str = AUDIENCE,
              issuer: str = ISSUER, lifetime: int = 3600, client: str = "claimpilot-ingestor") -> str:
        now = int(time.time())
        claims = {"iss": issuer, "aud": audience, "sub": str(uuid.uuid4()), "azp": client, "preferred_username": user,
                  "roles": roles, "iat": now, "nbf": now, "exp": now + lifetime}
        return jwt.encode(claims, self.key, algorithm="RS256", headers={"kid": self.kid})
