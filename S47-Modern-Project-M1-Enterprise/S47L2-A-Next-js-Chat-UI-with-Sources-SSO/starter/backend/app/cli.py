"""Ask from the terminal: python -m app.cli "question" --user paddy --tenant paddymaddy --groups all-staff"""
import argparse

from .answer import Answerer, ExtractiveFakeLLM
from .embeddings import HashingEmbedder
from .ingest import load_folder
from .main import DATA
from .models import Principal
from .retrieval import hybrid_search
from .store import InMemoryStore


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--user", default="paddy")
    ap.add_argument("--tenant", default="paddymaddy")
    ap.add_argument("--groups", default="all-staff")
    ap.add_argument("--show-hits", action="store_true")
    a = ap.parse_args()
    emb = HashingEmbedder()
    store = InMemoryStore(emb)
    store.upsert(load_folder(DATA))
    p = Principal(user=a.user, tenant=a.tenant, groups=a.groups.split(","))
    hits = hybrid_search(store, emb, p, a.question)
    if a.show_hits:
        for h in hits:
            print(f"  {h.chunk.id:<14} rrf={h.score:.4f} sim={h.similarity:.3f} vec#{h.vector_rank} kw#{h.keyword_rank}")
    ans = Answerer(ExtractiveFakeLLM()).answer(a.question, hits)
    print(("ABSTAINED (" + ans.reason + "): " if ans.abstained else "") + ans.answer)
    for c in ans.citations:
        print(f"  [{c.n}] {c.doc_id} {c.title} > {c.heading}")


if __name__ == "__main__":
    main()
