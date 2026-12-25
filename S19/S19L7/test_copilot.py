import pytest
from fastapi.testclient import TestClient

from embeddings import HashingEmbeddings
from hybrid import BM25, rrf
from store import LocalVectorStore


@pytest.fixture(scope="module")
def copilot():
    try:
        from copilot import Copilot
        return Copilot()
    except Exception as e:                                  # FlashRank model download not possible offline
        pytest.skip(f"FlashRank model not available: {e}")


def test_evaluation_meets_the_bar(copilot):
    from eval_copilot import evaluate
    m = evaluate(copilot, verbose=False)
    assert m["leaks"] == 0
    assert m["cited_right"] == m["answer_right"] == m["answerable"] and m["abstained_right"] == m["should_abstain"]
    assert m["route_right"] == m["routed"]


def test_keyword_side_finds_exact_codes():
    from indexer import sync
    store = LocalVectorStore()
    sync(store)
    bm = BM25()
    bm.index(store.rows.values())
    assert bm.search("error 809", k=1, groups=["all"])[0][0].id == "KB-IT-001#2"
    vec = store.search(HashingEmbeddings().embed_query("error 809"), k=8, groups=["all"])
    assert rrf(vec, bm.search("error 809", k=8, groups=["all"]))[0].id == "KB-IT-001#2"


def test_cited_answer_carries_source_metadata(copilot):
    r = copilot.ask("How fast must a P1 incident be resolved?", ["all", "it"])
    assert "4 hours" in r["answer"] and r["citations"][0]["doc_id"] == "KB-IT-004" and r["citations"][0]["updated"] == "2026-11-03"


def test_api_identity_and_rights(copilot):
    import api
    api.copilot = copilot
    c = TestClient(api.app)
    assert c.post("/ask", headers={"X-User": "nobody@example.com"}, json={"question": "hi"}).status_code == 401
    assert c.post("/reindex", headers={"X-User": "contractor@example.com"}).status_code == 403
    assert c.post("/reindex", headers={"X-User": "paddy@paddymaddy.com"}).json()["unchanged"] == 40
    r = c.post("/ask", headers={"X-User": "contractor@example.com"}, json={"question": "When is the general ledger locked at month end?"}).json()
    assert r["abstained"]
