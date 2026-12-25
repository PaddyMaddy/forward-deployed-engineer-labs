import base64

import fakeredis
import pytest

SECRET = "whsec_" + base64.b64encode(b"paddymaddy-practice-only-0123456789").decode()   # built at run time, not a real secret


@pytest.fixture
def secret(monkeypatch):
    monkeypatch.setenv("WEBHOOK_SECRET", SECRET)
    return SECRET


@pytest.fixture
def r():
    return fakeredis.FakeRedis(decode_responses=True)
