import shutil

import pytest
from fastapi.testclient import TestClient

from answer import check_citations
from indexer import sync
from store import LocalVectorStore


@pytest.fixture(scope="module")
def client():
    try:
        from app import app
    except Exception as e:                                # FlashRank model download not possible offline
        pytest.skip(f"FlashRank model not available: {e}")
    return TestClient(app)


def ask(client, user, q):
    return client.post("/ask", headers={"X-User": user}, json={"question": q})


def test_answer_has_a_valid_citation(client):
    r = ask(client, "paddy@paddymaddy.com", "How many days of annual leave do I get?").json()
    assert not r["abstained"] and "24 days" in r["answer"] and r["answer"].endswith("[1]")
    assert r["sources"][0]["doc_id"] == "KB-HR-001" and r["sources"][0]["updated"] == "2026-04-01"


def test_permission_filter_hides_hr_documents(client):
    assert "Band E2" in ask(client, "maddy@paddymaddy.com", "What is the salary band for a senior engineer?").json()["answer"]
    r = ask(client, "paddy@paddymaddy.com", "What is the salary band for a senior engineer?").json()
    assert r["abstained"] and r["sources"] == []


def test_filter_is_applied_inside_the_search():
    from embeddings import HashingEmbeddings
    store = LocalVectorStore()
    sync(store)
    hits = store.search(HashingEmbeddings().embed_query("salary band senior engineer"), k=40, groups=["all", "it"])
    assert hits and all(c.meta["access"] in ("all", "it") for c, _ in hits)


def test_abstains_when_nothing_is_relevant(client):
    assert ask(client, "paddy@paddymaddy.com", "What is the office wifi password?").json()["abstained"]


def test_unknown_user_and_reindex_rights(client):
    assert ask(client, "someone@example.com", "hi").status_code == 401
    assert client.post("/reindex", headers={"X-User": "maddy@paddymaddy.com"}).status_code == 403
    assert client.post("/reindex", headers={"X-User": "paddy@paddymaddy.com"}).json()["result"].startswith("added=0 changed=0 removed=0")


def test_citation_check_removes_made_up_sources():
    assert check_citations("Meals are capped [1]. Hotels too [7].", 2) == ("Meals are capped [1]. Hotels too .", [1])


def test_incremental_indexing_only_embeds_what_changed(tmp_path):
    kb = tmp_path / "kb"
    shutil.copytree("data/kb", kb)
    store = LocalVectorStore()
    first = sync(store, kb)
    assert len(first["added"]) == 40 and not first["changed"]
    p = kb / "expense-policy.md"
    p.write_text(p.read_text().replace("USD 50 per day in the US", "USD 65 per day in the US"))
    (kb / "travel-policy.md").unlink()
    second = sync(store, kb)
    assert second["changed"] == ["KB-FIN-001#1"] and not second["added"]
    assert second["removed"] == ["KB-FIN-002#0", "KB-FIN-002#1", "KB-FIN-002#2", "KB-FIN-002#3"]
    assert "USD 65" in store.rows["KB-FIN-001#1"].text
