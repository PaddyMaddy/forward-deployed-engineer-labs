"""Run every test on SQLite (always) and on PostgreSQL (when DATABASE_URL is set or embedded-postgres is installed)."""
import pytest

import pgtemp


@pytest.fixture(scope="session")
def _pg():
    with pgtemp.server() as url:
        yield url


@pytest.fixture(params=["sqlite", "postgresql"])
def db_url(request, tmp_path, _pg):
    if request.param == "sqlite":
        return f"sqlite:///{tmp_path / 'test.db'}"
    if _pg is None:
        pytest.skip("no PostgreSQL available")
    from sqlalchemy import create_engine, text
    eng = create_engine(_pg.replace("postgresql://", "postgresql+psycopg://"))
    with eng.begin() as c:                      # clean slate for each test
        c.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public"))
    eng.dispose()
    return _pg
