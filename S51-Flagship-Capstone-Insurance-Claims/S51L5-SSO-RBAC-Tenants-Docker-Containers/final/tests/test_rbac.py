import json
import time
import uuid

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from jwt.algorithms import RSAAlgorithm

from claims_api.app import create_app
from claims_api.auth import Verifier, make_actor_dependency, mask_pii

KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
TID = "7d3f1a2b-5c4e-4f60-9a1b-2c3d4e5f6a70"
RETAIL, PARTNERS = "1b2c3d4e-0000-4aaa-8bbb-00000000c001", "1b2c3d4e-0000-4aaa-8bbb-00000000c002"


class JWKS:
    def __init__(self):
        jwk = json.loads(RSAAlgorithm.to_jwk(KEY.public_key()))
        self.k = jwt.PyJWK({**jwk, "kid": "k1", "alg": "RS256"})

    def get_signing_key_from_jwt(self, token):
        return self.k


def tok(roles, groups=(RETAIL,), **over):
    now = int(time.time())
    c = {"aud": "api://paddymaddy-claims", "iss": f"https://login.microsoftonline.com/{TID}/v2.0", "oid": str(uuid.uuid4()),
         "preferred_username": "maddy@paddymaddy.com", "roles": list(roles), "groups": list(groups), "iat": now, "exp": now + 600, **over}
    return {"Authorization": "Bearer " + jwt.encode(c, KEY, algorithm="RS256", headers={"kid": "k1"})}


@pytest.fixture()
def api(wired):
    with TestClient(create_app(actor=make_actor_dependency("entra", Verifier(JWKS())))) as c:
        yield c


def test_no_token_and_bad_tokens(api):
    assert api.get("/claims").status_code == 401
    assert api.get("/claims", headers=tok(["Claims.Viewer"], aud="api://other")).status_code == 401
    assert api.get("/claims", headers=tok(["Claims.Viewer"], groups=(RETAIL, PARTNERS))).status_code == 403


def test_viewer_reads_but_cannot_decide(api):
    claim = api.post("/claims/intake", json={"pack": "CP-001"}, headers=tok(["Claims.Adjuster"])).json()
    assert api.get(f"/claims/{claim['id']}", headers=tok(["Claims.Viewer"])).status_code == 200
    r = api.post(f"/claims/{claim['id']}/decision", json={"action": "approve", "reason": "ok"}, headers=tok(["Claims.Viewer"]))
    assert r.status_code == 403 and "lacks 'decide'" in r.json()["detail"]


def test_high_value_needs_a_supervisor(api):
    claim = api.post("/claims/intake", json={"pack": "CP-002"}, headers=tok(["Claims.Adjuster"])).json()
    body = {"action": "approve", "reason": "police report and photos verified"}
    assert api.post(f"/claims/{claim['id']}/decision", json=body, headers=tok(["Claims.Adjuster"])).status_code == 403
    assert api.post(f"/claims/{claim['id']}/decision", json=body, headers=tok(["Claims.Supervisor"])).json()["status"] == "paid"


def test_siu_release_needs_siu_role_and_tenant_is_enforced(api):
    p = tok(["Claims.Adjuster"], groups=(PARTNERS,))
    claim = api.post("/claims/intake", json={"pack": "CP-003"}, headers=p).json()
    back = {"action": "route", "route": "adjuster", "reason": "investigation closed"}
    assert api.post(f"/claims/{claim['id']}/decision", json=back, headers=p).status_code == 403
    assert api.post(f"/claims/{claim['id']}/decision", json=back, headers=tok(["SIU.Investigator"], groups=(PARTNERS,))).json()["route"] == "adjuster"
    assert api.get(f"/claims/{claim['id']}", headers=tok(["Claims.Supervisor"])).status_code == 404       # other business unit
    assert api.post("/claims/intake", json={"pack": "CP-003"}, headers=tok(["Claims.Adjuster"])).status_code == 403


def test_pii_is_masked():
    assert mask_pii("paddy@paddymaddy.com called from (512) 555-0142 about 1PMSAMPLE0A004821") == "<email> called from <phone> about 1PM**********4821"
