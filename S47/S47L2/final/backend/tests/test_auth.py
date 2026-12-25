"""Entra ID token checks with a locally generated RSA key and in-memory JWKS (no network, no tenant needed)."""
import json
import time
import uuid

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from jwt.algorithms import RSAAlgorithm

from app.auth import CONFIG, EntraTokenVerifier
from app.main import create_app

TID = "7d3f1a2b-5c4e-4f60-9a1b-2c3d4e5f6a70"
G_ALL, G_HR = "0a1b2c3d-1111-4aaa-8bbb-000000000001", "0a1b2c3d-1111-4aaa-8bbb-000000000002"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


class StaticJWKS:
    """Stands in for PyJWKClient: serves our test public key under kid 'test-kid'."""
    def __init__(self):
        jwk = json.loads(RSAAlgorithm.to_jwk(KEY.public_key()))
        jwk.update(kid="test-kid", use="sig", alg="RS256")
        self.key = jwt.PyJWK(jwk)

    def get_signing_key_from_jwt(self, token):
        if jwt.get_unverified_header(token).get("kid") != "test-kid":
            raise jwt.InvalidTokenError("unknown kid")
        return self.key


def token(key=KEY, **over):
    now = int(time.time())
    claims = {"aud": "api://knowledge-copilot", "iss": f"https://login.microsoftonline.com/{TID}/v2.0", "tid": TID,
              "oid": str(uuid.uuid4()), "preferred_username": "paddy@paddymaddy.com", "scp": "Copilot.Ask",
              "groups": [G_ALL], "iat": now, "nbf": now, "exp": now + 3600}
    claims.update(over)
    claims = {k: v for k, v in claims.items() if v is not None}
    return jwt.encode(claims, key, algorithm="RS256", headers={"kid": "test-kid"})


V = EntraTokenVerifier(CONFIG, jwks_client=StaticJWKS())


def test_valid_token_maps_tenant_and_groups():
    p = V.verify(token(groups=[G_ALL, G_HR, "unknown-group"]))
    assert (p.user, p.tenant, p.groups) == ("paddy@paddymaddy.com", "paddymaddy", ["all-staff", "hr"])


@pytest.mark.parametrize("over,status,msg", [
    ({"exp": int(time.time()) - 3600}, 401, "token expired"),
    ({"aud": "api://someone-else"}, 401, "InvalidAudienceError"),
    ({"tid": "00000000-0000-4000-8000-000000000000", "iss": "https://login.microsoftonline.com/00000000-0000-4000-8000-000000000000/v2.0"}, 403, "tenant not onboarded"),
    ({"iss": "https://sts.windows.net/" + TID + "/"}, 401, "issuer does not match"),
    ({"scp": "User.Read"}, 403, "missing scope"),
    ({"_claim_names": {"groups": "src1"}, "groups": None}, 403, "group overage"),
])
def test_rejected_tokens(over, status, msg):
    with pytest.raises(Exception) as e:
        V.verify(token(**over))
    assert e.value.status_code == status and msg in e.value.detail


def test_wrong_signing_key_is_rejected():
    with pytest.raises(Exception) as e:
        V.verify(token(key=OTHER_KEY))
    assert e.value.status_code == 401 and "InvalidSignatureError" in e.value.detail


def test_api_needs_bearer_and_applies_groups():
    with TestClient(create_app(auth_mode="entra", verifier=V)) as c:
        q = {"question": "What are the compensation bands for L4 engineers?"}
        assert c.post("/ask", json=q).status_code == 401
        staff = c.post("/ask", json=q, headers={"Authorization": "Bearer " + token()}).json()
        hr = c.post("/ask", json=q, headers={"Authorization": "Bearer " + token(groups=[G_ALL, G_HR])}).json()
        assert staff["abstained"] and not hr["abstained"] and hr["citations"][0]["doc_id"] == "POL-HR-004"
        me = c.get("/me", headers={"Authorization": "Bearer " + token()}).json()
        assert me["tenant"] == "paddymaddy" and me["groups"] == ["all-staff"]


def test_doc_filter_limits_sources():
    with TestClient(create_app(auth_mode="entra", verifier=V)) as c:
        h = {"Authorization": "Bearer " + token()}
        r = c.post("/ask", json={"question": "What is the hotel limit per night?", "doc_filter": ["POL-EXP-002"]}, headers=h).json()
        assert r["abstained"]
        r = c.post("/ask", json={"question": "What is the hotel limit per night?", "doc_filter": ["POL-TRV-001"]}, headers=h).json()
        assert not r["abstained"] and {x["doc_id"] for x in r["citations"]} == {"POL-TRV-001"}
