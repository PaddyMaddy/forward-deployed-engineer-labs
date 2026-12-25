"""Every token case from the demo as a test (the issuer runs on a free local port)."""
import pytest
from fastapi.testclient import TestClient

import demo_tokens


@pytest.fixture(scope="module")
def results():
    iss, srv = demo_tokens.setup()
    client = TestClient(demo_tokens.app)
    out = {}
    for name, path, tok in demo_tokens.cases(iss):
        r = client.get(path, headers={"Authorization": f"Bearer {tok}"} if tok else {})
        out[name] = (r.status_code, r.json())
    srv.shutdown()
    return out


@pytest.mark.parametrize("case, status, detail", [
    ("valid token, scope Tickets.Read", 200, None),
    ("no token", 401, "missing bearer token"),
    ("expired token", 401, "token expired"),
    ("token for Microsoft Graph (wrong aud)", 401, "invalid token: InvalidAudienceError"),
    ("token from another tenant", 401, "invalid token: InvalidIssuerError"),
    ("alg=none, unsigned", 401, "invalid token: PyJWKClientError"),
    ("signed with an attacker's key", 401, "invalid token: InvalidSignatureError"),
    ("valid token, no Tickets.Read scope", 403, "missing scope Tickets.Read"),
    ("app role Tickets.Admin", 200, None),
    ("no app role", 403, "missing app role Tickets.Admin"),
])
def test_token_case(results, case, status, detail):
    code, body = results[case]
    assert code == status
    if detail:
        assert body["detail"] == detail
