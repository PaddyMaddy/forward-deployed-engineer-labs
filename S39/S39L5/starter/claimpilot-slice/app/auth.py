"""Validate Entra ID style access tokens (RS256, issuer, audience, expiry) and check app roles."""
from __future__ import annotations

import jwt
from fastapi import Depends, Header, HTTPException


class TokenVerifier:
    def __init__(self, jwks: dict, issuer: str, audience: str):
        self.keys = {k["kid"]: jwt.PyJWK(k) for k in jwks["keys"]}
        self.issuer, self.audience = issuer, audience

    def verify(self, token: str) -> dict:
        try:
            kid = jwt.get_unverified_header(token).get("kid")
            key = self.keys[kid]
            return jwt.decode(token, key.key, algorithms=["RS256"], audience=self.audience, issuer=self.issuer,
                              options={"require": ["exp", "iss", "aud"]})
        except (KeyError, jwt.PyJWTError) as e:
            raise HTTPException(status_code=401, detail=f"invalid token: {type(e).__name__}") from e


def require_role(*roles: str):
    """FastAPI dependency: the caller's token must carry one of the app roles."""
    def dep(authorization: str = Header(default=""), verifier: TokenVerifier = Depends(lambda: _VERIFIER["v"])) -> dict:
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="missing bearer token")
        claims = verifier.verify(authorization[7:])
        if not set(claims.get("roles", [])) & set(roles):
            raise HTTPException(status_code=403, detail=f"needs one of the roles {list(roles)}")
        return claims
    return dep


_VERIFIER: dict = {}


def use_verifier(v: TokenVerifier) -> None:
    _VERIFIER["v"] = v
