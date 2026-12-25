"""Row-level security against a real PostgreSQL (skipped unless DATABASE_URL and SVC_DATABASE_URL are set and
setup_db.sh has been run)."""
import os

import pytest

psycopg = pytest.importorskip("psycopg")
pytestmark = pytest.mark.skipif(not os.getenv("DATABASE_URL") or not os.getenv("SVC_DATABASE_URL"),
                                reason="needs a PostgreSQL with setup_db.sh applied")

from app.repo import PgRepo  # noqa: E402


@pytest.fixture
def app_repo():
    return PgRepo(os.environ["DATABASE_URL"])


def titles(rows):
    return [r["title"] for r in rows]


def test_viewer_sees_own_tenant_without_confidential(app_repo):
    rows = app_repo.list_tickets("paddymaddy", "viewer")
    assert {r["tenant_id"] for r in rows} == {"paddymaddy"} and all(r["sensitivity"] == "internal" for r in rows)


def test_agent_sees_confidential_of_own_tenant_only(app_repo):
    assert "Payroll export job failed overnight" in titles(app_repo.list_tickets("paddymaddy", "agent"))
    assert all(r["tenant_id"] == "acme-sample" for r in app_repo.list_tickets("acme-sample", "agent"))


def test_missing_tenant_fails_closed(app_repo):
    assert app_repo.list_tickets(None, "admin") == []


def test_cannot_write_into_other_tenant(app_repo):
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        app_repo.create_ticket("paddymaddy", "admin", "x", "paddy", row_tenant="acme-sample")


def test_cannot_update_other_tenant(app_repo):
    assert app_repo.close_ticket("paddymaddy", "agent", 4) == 0


def test_service_account_reads_all_tenants_no_confidential():
    rows = PgRepo(os.environ["SVC_DATABASE_URL"]).list_tickets(None, None)
    assert {r["tenant_id"] for r in rows} == {"paddymaddy", "acme-sample"} and all(r["sensitivity"] != "confidential" for r in rows)
