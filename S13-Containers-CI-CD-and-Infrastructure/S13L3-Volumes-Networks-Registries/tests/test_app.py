from fastapi.testclient import TestClient

from app import worker
from app.db import database_url
from app.main import app, redis_client

TEXT = "Weekly note.\n\nThe VPN profile expired on Sunday night. 37 users were disconnected every few minutes. Removing the profile fixed it."


def test_job_round_trip_through_redis_and_the_database(r):
    app.dependency_overrides[redis_client] = lambda: r
    c = TestClient(app)
    job = c.post("/jobs", json={"text": TEXT}).json()
    assert job["status"] == "queued" and c.get("/health").json() == {"status": "ok", "redis": True, "queued": 1}
    assert worker.process_once(r, timeout=1) == job["id"]
    done = c.get(f"/jobs/{job['id']}").json()
    assert done == {"id": job["id"], "status": "done", "summary": "The VPN profile expired on Sunday night. 37 users were disconnected every few minutes."}
    assert c.get("/jobs/nope").status_code == 404


def test_password_comes_from_a_secret_file(tmp_path, monkeypatch):
    (tmp_path / "pw").write_text("from-a-file\n")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("DB_PASSWORD_FILE", str(tmp_path / "pw"))
    assert database_url() == "postgresql+psycopg://summary:from-a-file@db:5432/summary"
