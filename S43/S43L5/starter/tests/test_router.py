import json
import sqlite3

import pytest
from fastapi.testclient import TestClient

import router.strangler as s
from migration.load_sql import load
from tools.parallel_run import main as parallel_run


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(s, "DIFFS", tmp_path / "shadow-diffs.jsonl")
    return TestClient(s.app)


def test_modes(client):
    s.state["cfg"] = {"mode": "legacy", "canary_percent": 0, "allowlist": [101]}
    assert client.get("/accounts/101/interest-preview").headers["X-Served-By"] == "new service"      # allowlist wins
    assert client.get("/accounts/103/interest-preview").headers["X-Served-By"] != "new service"
    s.state["cfg"] = {"mode": "new", "canary_percent": 0, "allowlist": []}
    assert client.get("/accounts/103/interest-preview").json()["total_interest"] == "158.48"


def test_canary_is_stable_per_account():
    cfg = {"mode": "canary", "canary_percent": 25, "allowlist": []}
    picks = {a: s.choose(a, cfg) for a in range(101, 109)}
    assert picks == {a: s.choose(a, cfg) for a in range(101, 109)}
    assert [a for a, p in picks.items() if p == "new"] == [103, 106, 107]


def test_shadow_logs_a_rate_drift(client, tmp_path, monkeypatch):
    db = str(tmp_path / "cardops.db")
    load(db)
    con = sqlite3.connect(db)
    con.execute("UPDATE disclosure_group SET int_rate='11.99' WHERE group_id='PLATINUM01' AND type_cd='01'")
    con.commit()
    monkeypatch.setenv("CARDOPS_REPO", "sql")
    monkeypatch.setenv("CARDOPS_DB", db)
    s.state["cfg"] = {"mode": "shadow", "canary_percent": 0, "allowlist": []}
    r = client.get("/accounts/103/interest-preview")
    assert r.headers["X-Served-By"] in ("legacy INTCALC", "recorded") and r.json()["total_interest"] == "158.48"
    diff = json.loads(s.DIFFS.read_text().splitlines()[0])
    assert diff["acct_id"] == 103 and diff["new"]["total_interest"] != "158.48"


def test_parallel_run_is_identical():
    assert parallel_run("2026-11-30") == 0
