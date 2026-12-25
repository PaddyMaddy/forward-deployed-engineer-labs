import pytest
from langchain_core.documents import Document

from advanced_retrieval import (baseline, build_store, compress, make_multi_query, make_rewriter, retrieve_multi,
                                retrieve_rewritten, rrf, tokens)
from offline_model import make_llm

FOOD = "What's the daily food allowance on a business trip abroad?"


@pytest.fixture(scope="module")
def store():
    return build_store()


@pytest.fixture(scope="module")
def reranker():
    try:
        from advanced_retrieval import CrossEncoderReranker
        return CrossEncoderReranker()
    except Exception as e:                       # no internet for the one-time 4 MB model download
        pytest.skip(f"FlashRank model not available: {e}")


def test_rrf_rewards_documents_found_by_several_queries():
    a, b, c = (Document(page_content=x, id=x) for x in "abc")
    assert [d.id for d in rrf([[a, b], [c, b], [b]])] == ["b", "a", "c"]


def test_baseline_misses_when_words_differ(store):
    assert "KB-FIN-001" not in [d.metadata["doc_id"] for d in baseline(store, FOOD)]


def test_rewrite_uses_policy_vocabulary(store):
    query, docs = retrieve_rewritten(store, make_rewriter(make_llm()), FOOD)
    assert "meals" in query and docs[0].metadata["doc_id"] == "KB-FIN-001"


def test_multi_query_returns_original_plus_variants(store):
    queries, docs = retrieve_multi(store, make_multi_query(make_llm()), "What paperwork does a new supplier need?")
    assert queries[0].startswith("What paperwork") and len(queries) == 3
    assert "KB-PRC-003" in [d.metadata["doc_id"] for d in docs[:3]]


def test_rerank_puts_the_answer_first(store, reranker):
    _, docs = retrieve_multi(store, make_multi_query(make_llm()), FOOD)
    ranked = reranker.rerank(FOOD, docs, top_n=3)
    assert ranked[0][0].metadata["doc_id"] == "KB-FIN-001" and ranked[0][1] > ranked[1][1]


def test_compression_keeps_the_answer_with_fewer_tokens(store, reranker):
    _, docs = retrieve_multi(store, make_multi_query(make_llm()), FOOD)
    top = [d for d, _ in reranker.rerank(FOOD, docs, top_n=3)]
    small = compress(FOOD, top, reranker)
    assert tokens(small) < tokens(top) and "USD 60 per day abroad" in small[0].page_content
