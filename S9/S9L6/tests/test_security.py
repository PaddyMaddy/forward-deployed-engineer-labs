from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi.testclient import TestClient

from app import main, security


@pytest.fixture(autouse=True)
def secret(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "x" * 48)                 # test-only value, long enough for HS256


@pytest.fixture
def client():
    main._redis = None
    return TestClient(main.app)


def login(client, user="paddy", password="Paddy 2026 demo", scope=None):
    data = {"username": user, "password": password}
    if scope:
        data["scope"] = scope
    return client.post("/v1/auth/token", data=data)


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def test_login_and_me(client):
    r = login(client)
    assert r.status_code == 200 and r.json()["token_type"] == "bearer" and r.json()["expires_in"] == 900
    claims = jwt.decode(r.json()["access_token"], options={"verify_signature": False})
    assert claims["sub"] == "paddy" and claims["aud"] == "ticket-api" and len(claims["jti"]) == 32
    assert client.get("/v1/me", headers=bearer(r.json()["access_token"])).json()["scopes"] == ["tickets:read", "tickets:write", "admin"]


def test_wrong_password_and_unknown_user(client):
    assert login(client, password="wrong password").status_code == 401
    assert login(client, user="nobody").status_code == 401
    assert client.get("/v1/me").status_code == 401


def test_scopes(client):
    viewer = login(client, "viewer", "Viewer 2026 demo").json()["access_token"]
    assert client.get("/v1/tickets", headers=bearer(viewer)).status_code == 200
    r = client.post("/v1/tickets", json={"title": "New printer"}, headers=bearer(viewer))
    assert r.status_code == 403 and r.json()["detail"] == "Missing scope: tickets:write"
    maddy = login(client, "maddy", "Maddy 2026 demo").json()["access_token"]
    assert client.post("/v1/tickets", json={"title": "New printer"}, headers=bearer(maddy)).json()["created_by"] == "maddy"
    assert client.delete("/v1/tickets/1001", headers=bearer(maddy)).status_code == 403
    assert login(client, "maddy", "Maddy 2026 demo", scope="admin").status_code == 400     # cannot ask for more


def test_expired_tampered_and_wrong_audience(client):
    user = security.demo_users()["paddy"]
    old = security.create_access_token(user, ["tickets:read"], now=datetime.now(UTC) - timedelta(hours=1))
    assert client.get("/v1/tickets", headers=bearer(old)).json()["detail"] == "Token expired"
    good = security.create_access_token(user, ["tickets:read"])
    tampered = good[:-2] + ("AA" if not good.endswith("AA") else "BB")
    assert client.get("/v1/tickets", headers=bearer(tampered)).json()["detail"] == "Invalid token"
    other = jwt.encode({"sub": "paddy", "aud": "another-api", "iss": security.ISSUER, "iat": datetime.now(UTC),
                        "exp": datetime.now(UTC) + timedelta(minutes=5), "jti": "x"}, "x" * 48, algorithm="HS256")
    assert client.get("/v1/tickets", headers=bearer(other)).json()["detail"] == "Invalid token"
    none_alg = jwt.encode({"sub": "paddy"}, key=None, algorithm="none")
    assert client.get("/v1/tickets", headers=bearer(none_alg)).status_code == 401


def test_logout_revokes_the_token(client):
    token = login(client).json()["access_token"]
    assert client.post("/v1/auth/logout", headers=bearer(token)).status_code == 204
    r = client.get("/v1/me", headers=bearer(token))
    assert r.status_code == 401 and r.json()["detail"] == "Token revoked"
    assert 0 < main.get_redis().ttl(f"revoked:{jwt.decode(token, options={'verify_signature': False})['jti']}") <= 900


def test_api_keys(client):
    admin = login(client).json()["access_token"]
    key = client.post("/v1/admin/api-keys", json={"client": "monitoring (sample)"}, headers=bearer(admin)).json()["api_key"]
    assert key.startswith("pmk_")
    assert client.get("/v1/integrations/tickets", headers={"X-API-Key": key}).json()["client"] == "monitoring (sample)"
    assert client.get("/v1/integrations/tickets", headers={"X-API-Key": key[:-1] + "Z"}).status_code == 401
    assert client.get("/v1/integrations/tickets").status_code == 401
    key_id = key.split("_")[1]
    main.API_KEYS.keys[key_id]["revoked"] = True
    assert client.get("/v1/integrations/tickets", headers={"X-API-Key": key}).status_code == 401
    assert all("hash" in v and key.split("_", 2)[2] not in str(v) for v in main.API_KEYS.keys.values())   # no clear secrets stored


def test_password_hashes_are_argon2id():
    h = security.password_hash.hash("Paddy 2026 demo")
    assert h.startswith("$argon2id$") and security.password_hash.verify("Paddy 2026 demo", h)
