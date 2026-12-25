"""Incremental indexing: compare each chunk's content hash with what the store already holds and only embed what changed.
Usage: python indexer.py   (run it again after editing or deleting a file in data/kb/)"""
from __future__ import annotations

from pathlib import Path

from embeddings import HashingEmbeddings
from kb import load_kb
from store import Chunk

HERE = Path(__file__).parent


def plan(current: dict[str, str], stored: dict[str, str]) -> dict[str, list[str]]:
    return {"added": sorted(set(current) - set(stored)),
            "changed": sorted(i for i in set(current) & set(stored) if current[i] != stored[i]),
            "removed": sorted(set(stored) - set(current)),
            "unchanged": sorted(i for i in set(current) & set(stored) if current[i] == stored[i])}


def sync(store, kb_dir: Path = HERE / "data" / "kb", embeddings=None) -> dict[str, list[str]]:
    embeddings = embeddings or HashingEmbeddings()
    docs = {d.id: d for d in load_kb(kb_dir)}
    diff = plan({i: d.metadata["sha"] for i, d in docs.items()}, store.ids_with_sha())
    todo = [docs[i] for i in diff["added"] + diff["changed"]]
    vectors = embeddings.embed_documents([d.page_content for d in todo]) if todo else []
    store.upsert([Chunk(d.id, d.page_content, d.metadata, v) for d, v in zip(todo, vectors)])
    if diff["removed"]:
        store.delete(diff["removed"])
    return diff


def summary(diff) -> str:
    return " ".join(f"{k}={len(v)}" for k, v in diff.items()) + (f"  embedded={len(diff['added']) + len(diff['changed'])}")


if __name__ == "__main__":
    import json
    from store import LocalVectorStore
    # The local store lives in memory, so this demo keeps the hashes of the last run in index_state.json
    state = HERE / "index_state.json"
    store = LocalVectorStore()
    if state.exists():
        for i, sha in json.loads(state.read_text()).items():
            store.rows[i] = Chunk(i, "", {"sha": sha, "access": "all"})
    diff = sync(store)
    state.write_text(json.dumps(store.ids_with_sha(), indent=1))
    print(summary(diff))
    for k in ("added", "changed", "removed"):
        if diff[k] and len(diff[k]) < 10:
            print(f"  {k}: {', '.join(diff[k])}")
