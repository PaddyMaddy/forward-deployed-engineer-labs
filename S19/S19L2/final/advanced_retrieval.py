"""Four ways to make retrieval better than "embed the question, take the top k":
query rewriting, multi-query with reciprocal rank fusion, cross-encoder reranking and contextual compression."""
from __future__ import annotations

import os
import re
import tempfile
from collections import defaultdict
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import InMemoryVectorStore

from embeddings import HashingEmbeddings
from kb import load_kb

HERE = Path(__file__).parent


# ---------- 0. the baseline everyone starts with ----------
def build_store(kb_dir: Path = HERE / "data" / "kb", embeddings=None) -> InMemoryVectorStore:
    store = InMemoryVectorStore(embeddings or HashingEmbeddings())
    store.add_documents(load_kb(kb_dir))
    return store


def baseline(store: InMemoryVectorStore, question: str, k: int = 3) -> list[Document]:
    return store.similarity_search(question, k=k)


# ---------- 1. query rewriting ----------
def make_rewriter(llm):
    prompt = ChatPromptTemplate.from_messages([("system", (HERE / "prompts" / "rewrite.txt").read_text()),
                                               ("human", "Question: {question}")])
    return prompt | llm | StrOutputParser()


def retrieve_rewritten(store, rewriter, question: str, k: int = 3) -> tuple[str, list[Document]]:
    query = rewriter.invoke({"question": question}).strip()
    return query, store.similarity_search(query, k=k)


# ---------- 2. multi-query + reciprocal rank fusion ----------
def make_multi_query(llm, n: int = 3):
    system = (HERE / "prompts" / "multi_query.txt").read_text().replace("{n}", str(n))
    prompt = ChatPromptTemplate.from_messages([("system", system), ("human", "Question: {question}")])
    split = lambda text: [line.strip(" -*0123456789.").strip() for line in text.splitlines() if line.strip()][:n]
    return prompt | llm | StrOutputParser() | split


def rrf(result_lists: list[list[Document]], k: int = 60) -> list[Document]:
    """Reciprocal rank fusion: a document's score is the sum of 1/(k + rank) over every list it appears in."""
    scores, docs = defaultdict(float), {}
    for results in result_lists:
        for rank, doc in enumerate(results, start=1):
            scores[doc.id] += 1.0 / (k + rank)
            docs[doc.id] = doc
    return [docs[i] for i in sorted(scores, key=scores.get, reverse=True)]


def retrieve_multi(store, multi_query, question: str, k: int = 3, per_query: int = 4) -> tuple[list[str], list[Document]]:
    queries = [question] + [q for q in multi_query.invoke({"question": question}) if q.lower() != question.lower()]
    fused = rrf([store.similarity_search(q, k=per_query) for q in queries])
    return queries, fused[: max(k, per_query * 2)]


# ---------- 3. reranking with a cross-encoder ----------
class CrossEncoderReranker:
    """FlashRank runs a small cross-encoder (ms-marco-TinyBERT-L-2-v2, about 4 MB, downloaded once) on the CPU.
    A cross-encoder reads the question and the passage together, so it scores relevance far better than the
    vector similarity used for the first, fast retrieval. Hosted alternatives: Cohere Rerank, Voyage rerank,
    or a bge-reranker model on your own GPU."""

    def __init__(self, model: str = "ms-marco-TinyBERT-L-2-v2"):
        from flashrank import Ranker
        cache = os.getenv("FLASHRANK_CACHE", os.path.join(tempfile.gettempdir(), "flashrank"))
        self.ranker = Ranker(model_name=model, cache_dir=cache)

    def score(self, question: str, texts: list[str]) -> list[float]:
        from flashrank import RerankRequest
        res = self.ranker.rerank(RerankRequest(query=question, passages=[{"id": i, "text": t} for i, t in enumerate(texts)]))
        by_id = {r["id"]: float(r["score"]) for r in res}
        return [by_id[i] for i in range(len(texts))]

    def rerank(self, question: str, docs: list[Document], top_n: int = 3) -> list[tuple[Document, float]]:
        scored = zip(docs, self.score(question, [d.page_content for d in docs]))
        return sorted(scored, key=lambda x: x[1], reverse=True)[:top_n]


# ---------- 4. contextual compression ----------
def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.;])\s+", text) if s.strip()]


def compress(question: str, docs: list[Document], reranker: CrossEncoderReranker, min_score: float = 0.05) -> list[Document]:
    """Keep only the sentences of the retrieved chunks that the cross-encoder finds relevant to the question,
    so the prompt carries the answer and not the whole neighbourhood (fewer tokens, less distraction)."""
    out = []
    for d in docs:
        sents = sentences(d.page_content)
        keep = [s for s, sc in zip(sents, reranker.score(question, sents)) if sc >= min_score]
        if keep:
            out.append(Document(page_content=" ".join(keep), id=d.id, metadata=d.metadata))
    return out


def tokens(docs: list[Document]) -> int:
    return sum(len(d.page_content) // 4 for d in docs)          # rough: about 4 characters per token
