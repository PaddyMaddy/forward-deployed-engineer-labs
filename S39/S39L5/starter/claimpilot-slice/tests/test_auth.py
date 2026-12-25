import pytest
from fastapi import HTTPException

from app.auth import TokenVerifier
from lab.mock_idp import AUDIENCE, ISSUER, MockIdP
from lab.wire import build


def test_valid_token_and_claims():
    idp = MockIdP()
    claims = TokenVerifier(idp.jwks(), ISSUER, AUDIENCE).verify(idp.token(["reviewer"]))
    assert claims["roles"] == ["reviewer"] and claims["aud"] == AUDIENCE


@pytest.mark.parametrize("make", [
    lambda idp: idp.token(["reviewer"], lifetime=-10),                 # expired
    lambda idp: idp.token(["reviewer"], audience="api://other"),       # wrong audience
    lambda idp: idp.token(["reviewer"], issuer="https://evil.example.com"),
    lambda idp: MockIdP().token(["reviewer"]),                         # signed by another key with the same kid
])
def test_bad_tokens_are_rejected(make):
    idp = MockIdP()
    with pytest.raises(HTTPException) as e:
        TokenVerifier(idp.jwks(), ISSUER, AUDIENCE).verify(make(idp))
    assert e.value.status_code == 401


def test_roles_are_enforced_by_the_api():
    api, idp, *_ = build()
    assert api.get("/review-tasks").status_code == 401
    assert api.get("/review-tasks", headers={"Authorization": "Bearer " + idp.token(["ops_viewer"])}).status_code == 403
    assert api.get("/review-tasks", headers={"Authorization": "Bearer " + idp.token(["reviewer"])}).status_code == 200
