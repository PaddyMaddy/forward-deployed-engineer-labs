"""Compare the retrieval strategies on 10 labeled questions: is the right policy in the top 3 (hit@3) and first (hit@1)?
Usage:  python compare.py            (table)
        python compare.py --show "How many vacation days do I get?"   (every stage for one question)"""
import json
import sys
from pathlib import Path

from advanced_retrieval import (CrossEncoderReranker, baseline, build_store, compress, make_multi_query, make_rewriter,
                                retrieve_multi, retrieve_rewritten, tokens)
from offline_model import make_llm

HERE = Path(__file__).parent


def ids(docs):
    return [d.metadata["doc_id"] for d in docs]


def run_all(store, rewriter, multi, reranker, q):
    base = baseline(store, q)
    _, rew = retrieve_rewritten(store, rewriter, q)
    _, multi_docs = retrieve_multi(store, multi, q)
    wide = baseline(store, q, k=10)
    base_rr = [d for d, _ in reranker.rerank(q, wide, top_n=3)]
    reranked = [d for d, _ in reranker.rerank(q, multi_docs, top_n=3)]
    return {"baseline": base, "baseline k=10+rerank": base_rr, "rewrite": rew, "multi-query+RRF": multi_docs[:3],
            "multi+RRF+rerank": reranked}


def table():
    store, llm, reranker = build_store(), make_llm(), CrossEncoderReranker()
    rewriter, multi = make_rewriter(llm), make_multi_query(llm)
    qs = json.loads((HERE / "data" / "eval_questions.json").read_text())
    hits = {}
    print(f"{'question':<50} {'base':>5} {'b+rr':>5} {'rewr':>5} {'multi':>5} {'m+rr':>5}")
    for item in qs:
        res = run_all(store, rewriter, multi, reranker, item["q"])
        marks = []
        for name, docs in res.items():
            got = ids(docs)
            hits.setdefault(name, [0, 0])
            hits[name][0] += item["expected"] in got[:1]
            hits[name][1] += item["expected"] in got[:3]
            marks.append("1" if item["expected"] in got[:1] else "3" if item["expected"] in got[:3] else "-")
        print(f"{item['q'][:49]:<50} " + " ".join(f"{m:>5}" for m in marks))
    print("(1 = right policy ranked first, 3 = in the top 3, - = missed)")
    for name, (h1, h3) in hits.items():
        print(f"{name:<21} hit@1 {h1}/{len(qs)}   hit@3 {h3}/{len(qs)}")
    return hits


def show(q):
    store, llm, reranker = build_store(), make_llm(), CrossEncoderReranker()
    print("QUESTION:", q)
    print("\n[baseline top 3]");  [print("  ", d.id, d.page_content[:80]) for d in baseline(store, q)]
    rq, docs = retrieve_rewritten(store, make_rewriter(llm), q)
    print("\n[rewritten query]", rq); [print("  ", d.id, d.page_content[:80]) for d in docs]
    queries, fused = retrieve_multi(store, make_multi_query(llm), q)
    print("\n[multi-query]"); [print("   q:", x) for x in queries]
    print("[fused with RRF]"); [print("  ", d.id, d.page_content[:80]) for d in fused[:5]]
    ranked = reranker.rerank(q, fused, top_n=3)
    print("\n[reranked by the cross-encoder]"); [print(f"   {s:.3f}", d.id, d.page_content[:70]) for d, s in ranked]
    top = [d for d, _ in ranked]
    small = compress(q, top, reranker)
    print(f"\n[compressed context] {tokens(top)} -> {tokens(small)} tokens"); [print("  ", d.id, d.page_content) for d in small]


if __name__ == "__main__":
    show(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else table()
