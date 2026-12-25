"""A simple, complete RAG pipeline: ingest -> chunk -> embed -> store (Chroma) -> hybrid retrieve (dense + BM25, RRF)
-> answer with citations -> check that every answer sentence is supported by a retrieved chunk."""
from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path

import bm25s
import numpy as np
from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
PROMPT = ("Answer using ONLY the context. After each fact cite its chunk id in brackets, e.g. [kb0010001.md#0]. "
          "If the answer is not in the context, say \"I don't know\".\n\nContext:\n{context}\n\nQuestion: {question}")


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBED_MODEL, device="cpu")


def embed(texts: list[str]) -> np.ndarray:
    return _model().encode(texts, normalize_embeddings=True, show_progress_bar=False).astype("float32")


def chunk(folder: Path = DOCS) -> list[Document]:
    md = MarkdownHeaderTextSplitter([("#", "title"), ("##", "section")], strip_headers=False)
    rec = RecursiveCharacterTextSplitter(chunk_size=350, chunk_overlap=50)
    out = []
    for p in sorted(folder.glob("*.md")):
        parts = rec.split_documents(md.split_text(p.read_text(encoding="utf-8")))
        for i, c in enumerate(parts):
            c.metadata |= {"source": p.name, "chunk_id": f"{p.name}#{i}"}
            out.append(c)
    return out


class Index:
    """Chroma for dense vectors (persistent in rag_db/) and BM25 for keywords over the same chunks."""

    def __init__(self, chunks: list[Document], path: Path = ROOT / "rag_db"):
        import chromadb
        self.chunks = {c.metadata["chunk_id"]: c for c in chunks}
        self.ids = list(self.chunks)
        client = chromadb.PersistentClient(path=str(path))
        self.col = client.get_or_create_collection("rag_chunks", embedding_function=None, configuration={"hnsw": {"space": "cosine"}})
        texts = [c.page_content for c in chunks]
        self.col.upsert(ids=self.ids, documents=texts, embeddings=embed(texts).tolist(), metadatas=[{k: str(v) for k, v in c.metadata.items()} for c in chunks])
        self.bm25 = bm25s.BM25()
        self.bm25.index(bm25s.tokenize(texts, stopwords="en", show_progress=False), show_progress=False)

    def retrieve(self, question: str, k: int = 3) -> list[Document]:
        dense = self.col.query(query_embeddings=embed([question]).tolist(), n_results=min(10, len(self.ids)))["ids"][0]
        res, _ = self.bm25.retrieve(bm25s.tokenize([question], stopwords="en", show_progress=False), k=min(10, len(self.ids)), show_progress=False)
        lexical = [self.ids[i] for i in res[0]]
        scores: dict[str, float] = {}
        for ranking in (dense, lexical):
            for r, cid in enumerate(ranking, 1):
                scores[cid] = scores.get(cid, 0) + 1 / (60 + r)
        return [self.chunks[c] for c in sorted(scores, key=scores.get, reverse=True)[:k]]


def extractive(question: str, chunks: list[Document]) -> str:
    sents = [(s.strip(), c.metadata["chunk_id"]) for c in chunks for s in re.split(r"(?<=[.!?])\s+|\n+", c.page_content)
             if len(s.split()) > 4 and not s.startswith("#")]
    sims = embed([s for s, _ in sents]) @ embed([question])[0]
    return " ".join(f"{sents[i][0]} [{sents[i][1]}]" for i in np.argsort(-sims)[:2])


def supported(answer: str, chunks: list[Document], threshold: float = 0.6) -> float:
    """Cheap faithfulness check: an answer sentence counts as supported when (1) a retrieved sentence is close in meaning
    (cosine >= threshold) and (2) every number in it also appears in the retrieved text. Meaning alone misses
    "6 characters" vs "14 characters"; the number rule catches it."""
    ans = [re.sub(r"\[[^\]]+\]", "", s).strip() for s in re.split(r"(?<=[.!?])\s+", answer) if len(s.split()) > 3]
    src = [s for c in chunks for s in re.split(r"(?<=[.!?])\s+|\n+", c.page_content) if s.strip()]
    if not ans or not src:
        return 0.0
    close = (embed(ans) @ embed(src).T).max(1) >= threshold
    numbers = set(re.findall(r"\d+(?:\.\d+)?", " ".join(src)))
    grounded = [set(re.findall(r"\d+(?:\.\d+)?", a)) <= numbers for a in ans]
    return float(np.mean([c and g for c, g in zip(close, grounded)]))


def ask(index: Index, question: str) -> dict:
    chunks = index.retrieve(question)
    if os.getenv("OPENAI_API_KEY"):
        from openai import OpenAI
        context = "\n".join(f"[{c.metadata['chunk_id']}] {c.page_content}" for c in chunks)
        text = OpenAI().responses.create(model="gpt-6.2-sol", input=PROMPT.format(context=context, question=question), reasoning={"effort": "low"}).output_text
        mode = "llm"
    else:
        text, mode = extractive(question, chunks), "extractive"
    cited = sorted(set(re.findall(r"\[([^\]]+)\]", text)))
    return {"question": question, "answer": text, "mode": mode, "sources": [c.metadata["chunk_id"] for c in chunks], "cited": cited,
            "supported": round(supported(text, chunks), 2)}
