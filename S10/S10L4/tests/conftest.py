"""Start the mock partner API on a real local port for the whole test session (port 9311)."""
import json
import threading
import time

import httpx
import pytest
import uvicorn

import partner_api
from partner_client import CredentialStore

PORT = 9311
BASE = f"http://127.0.0.1:{PORT}"


@pytest.fixture(scope="session")
def server():
    srv = uvicorn.Server(uvicorn.Config(partner_api.app, host="127.0.0.1", port=PORT, log_level="warning"))
    t = threading.Thread(target=srv.run, daemon=True)
    t.start()
    for _ in range(100):
        try:
            httpx.get(BASE + "/docs", timeout=0.5)
            break
        except httpx.TransportError:
            time.sleep(0.1)
    yield BASE
    srv.should_exit = True
    t.join(5)


@pytest.fixture(autouse=True)
def fresh(server):
    partner_api.reset()
    partner_api.LIMITS.update(capacity=5.0, per_second=5.0)
    partner_api.TOKEN_TTL["seconds"] = 300
    partner_api.BREAKING["rename_email"] = False


@pytest.fixture
def store(tmp_path):
    s = CredentialStore(tmp_path / "partner.json")
    s.write({"client_id": partner_api.CLIENT_ID, "client_secret": "sample-secret-v1", "secret_id": "sec_1"})
    return s
