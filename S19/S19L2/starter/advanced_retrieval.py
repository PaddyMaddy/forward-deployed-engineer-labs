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
    # TODO: ChatPromptTemplate (system = prompts/rewrite.txt, human = "Question: {question}") | llm | StrOutputParser()
    raise NotImplementedError


def retrieve_rewritten(store, rewriter, question: str, k: int = 3) -> tuple[str, list[Document]]:
    # TODO: rewrite the question, then search with the rewritten query
    raise NotImplementedError


# ---------- 2. multi-query + reciprocal rank fusion ----------
def make_multi_query(llm, n: int = 3):
    # TODO: prompt from prompts/multi_query.txt, then split the reply into one query per line
    raise NotImplementedError


def rrf(result_lists: list[list[Document]], k: int = 60) -> list[Document]:
    # TODO: score(doc) = sum over lists of 1 / (k + rank); return the documents best first
    raise NotImplementedError


def retrieve_multi(store, multi_query, question: str, k: int = 3, per_query: int = 4) -> tuple[list[str], list[Document]]:
    # TODO: search with the original question and every variant, fuse the lists with rrf()
    raise NotImplementedError


# ---------- 3. reranking with a cross-encoder ----------
class CrossEncoderReranker:
    """TODO: wrap flashrank.Ranker(model_name="ms-marco-TinyBERT-L-2-v2") with score() and rerank()."""

    def score(self, question: str, texts: list[str]) -> list[float]:
        raise NotImplementedError

    def rerank(self, question: str, docs: list[Document], top_n: int = 3) -> list[tuple[Document, float]]:
        raise NotImplementedError


# ---------- 4. contextual compression ----------
def compress(question: str, docs: list[Document], reranker: CrossEncoderReranker, min_score: float = 0.05) -> list[Document]:
    # TODO: keep only the sentences the reranker scores as relevant
    raise NotImplementedError


def tokens(docs: list[Document]) -> int:
    return sum(len(d.page_content) // 4 for d in docs)          # rough: about 4 characters per token
