"""python -m minirag ask "question"  |  python -m minirag eval"""
import json
import sys
from pathlib import Path

from .pipeline import ROOT, Index, ask, chunk

EVAL = ROOT / "data" / "rag_eval.jsonl"


def evaluate(index: Index) -> dict:
    items = [json.loads(x) for x in EVAL.read_text(encoding="utf-8").splitlines() if x.strip()]
    rows = []
    for it in items:
        out = ask(index, it["q"])
        srcs = [s.split("#")[0] for s in out["sources"]]
        rank = srcs.index(it["source"]) + 1 if it["source"] in srcs else None
        rows.append({"q": it["q"], "rank": rank, "cites_right_doc": any(c.startswith(it["source"]) for c in out["cited"]), "supported": out["supported"]})
    n = len(rows)
    summary = {"questions": n, "hit@3": sum(r["rank"] is not None for r in rows) / n, "mrr": round(sum(1 / r["rank"] for r in rows if r["rank"]) / n, 3),
               "citation_ok": sum(r["cites_right_doc"] for r in rows) / n, "supported": round(sum(r["supported"] for r in rows) / n, 2)}
    for r in rows:
        if not r["rank"] or not r["cites_right_doc"]:
            print(f"  MISS {r['q']!r} rank={r['rank']} cites_right_doc={r['cites_right_doc']}")
    return summary


def main(argv):
    chunks = chunk()
    index = Index(chunks)
    print(f"indexed {len(chunks)} chunks from {len({c.metadata['source'] for c in chunks})} documents")
    if argv and argv[0] == "eval":
        print(json.dumps(evaluate(index)))
    else:
        out = ask(index, " ".join(argv[1:]) if argv[1:] else "How long must a password be?")
        print(f"Q: {out['question']}\n{out['mode']}: {out['answer']}\nsources: {out['sources']}  supported: {out['supported']}")


if __name__ == "__main__":
    main(sys.argv[1:])
