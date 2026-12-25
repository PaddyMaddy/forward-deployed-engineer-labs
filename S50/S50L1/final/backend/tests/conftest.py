import sys
from pathlib import Path

import fakeredis
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import make_engine  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture()
def env():
    engine, r = make_engine("sqlite:///:memory:"), fakeredis.FakeRedis()
    with TestClient(create_app(engine=engine, r=r)) as c:
        yield c, engine, r
