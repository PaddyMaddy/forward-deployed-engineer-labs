import os

import pytest
from fastapi.testclient import TestClient

import pgtemp


@pytest.fixture(scope="session")
def client():
    with pgtemp.server() as url:
        if url is None:
            pytest.skip("no PostgreSQL: set DATABASE_URL or `pip install embedded-postgres`")
        os.environ["DATABASE_URL"] = url
        import load_data
        from analytics import api
        load_data.load(url)
        api._engine, api._cache = None, None          # fresh engine and in-memory cache for this run
        with TestClient(api.app) as c:
            yield c
        api.engine().dispose()
