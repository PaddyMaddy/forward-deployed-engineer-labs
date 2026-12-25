"""Dense retrieval with FAISS (in memory) and Chroma (persistent, with metadata filters)."""
from __future__ import annotations

from functools import lru_cache

import faiss

from common import HERE, embed, load_kb


def faiss_search(query: str, k: int = 3):
    docs = load_kb()
    vecs = embed([f"{d['title']}. {d['text']}" for d in docs])
    index = faiss.IndexFlatIP(vecs.shape[1])          # inner product on normalized vectors = cosine similarity
    index.add(vecs)
    scores, idx = index.search(embed([query]), k)
    return [(docs[i]["id"], docs[i]["title"], round(float(s), 3)) for s, i in zip(scores[0], idx[0])]


@lru_cache(maxsize=1)
def chroma_collection(path: str = str(HERE / "chroma_db")):
    """A persistent Chroma collection on disk (folder chroma_db/), filled once per run."""
    import chromadb
    client = chromadb.PersistentClient(path=path)
    # we bring our own vectors (embedding_function=None) and ask the HNSW index for cosine distance
    col = client.get_or_create_collection("kb_articles", embedding_function=None, configuration={"hnsw": {"space": "cosine"}})
    docs = load_kb()
    col.upsert(ids=[d["id"] for d in docs], documents=[d["text"] for d in docs], embeddings=embed([f"{d['title']}. {d['text']}" for d in docs]).tolist(),
               metadatas=[{"title": d["title"], "topic": "security" if d["id"] in ("KB0010003", "KB0010007", "KB0010012") else "general"} for d in docs])
    return col


def chroma_search(query: str, k: int = 3, where: dict | None = None):
    res = chroma_collection().query(query_embeddings=embed([query]).tolist(), n_results=k, where=where)
    return [(i, m["title"], round(1 - dist, 3)) for i, m, dist in zip(res["ids"][0], res["metadatas"][0], res["distances"][0])]


if __name__ == "__main__":
    q = "my vpn keeps disconnecting all the time"
    print(f"query: {q!r}")
    print("FAISS :", faiss_search(q))
    print("Chroma:", chroma_search(q))
    print("Chroma with where={'topic': 'security'} for 'someone stole my notebook computer':", chroma_search("someone stole my notebook computer", where={"topic": "security"}))
