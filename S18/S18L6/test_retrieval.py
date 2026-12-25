import dense_stores
import hybrid
import llamaindex_rag
from common import hit_at_k, load_kb, mrr


def test_kb_loads():
    kb = load_kb()
    assert len(kb) == 12 and kb[0]["id"] == "KB0010001"


def test_metrics():
    assert hit_at_k([["a", "b"], ["c", "d"]], ["b", "x"], 1) == 0 and mrr([["a", "b"]], ["b"]) == 0.5


def test_rrf_rewards_agreement():
    assert hybrid.rrf(["a", "b", "c"], ["b", "a", "c"])[0] in ("a", "b")
    assert hybrid.rrf(["a", "b"], ["c", "b"])[0] == "b"          # second in both beats first in only one


def test_dense_and_hybrid_find_every_article_in_top3():
    r = hybrid.main()
    assert r["dense"]["hit@3"] == 1.0 and r["hybrid (RRF)"]["hit@3"] == 1.0 and r["BM25"]["hit@1"] >= 0.8


def test_faiss_and_chroma_agree():
    q = "laptop battery is getting fat"
    assert dense_stores.faiss_search(q)[0][0] == dense_stores.chroma_search(q)[0][0] == "KB0010004"


def test_llamaindex_rag_cites_sources(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    out = llamaindex_rag.answer("what does error 0x80070005 mean?")
    assert out["sources"][0][0] == "KB0010005" and "[KB0010005]" in out["answer"]
