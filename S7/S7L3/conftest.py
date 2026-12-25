"""pytest fixture: a PostgreSQL URL for the whole test session (skips the tests when no PostgreSQL is available)."""
import pytest

import pgtemp


@pytest.fixture(scope="session")
def pg_url():
    with pgtemp.server() as url:
        if url is None:
            pytest.skip("no PostgreSQL: set DATABASE_URL or `pip install embedded-postgres`")
        yield url
