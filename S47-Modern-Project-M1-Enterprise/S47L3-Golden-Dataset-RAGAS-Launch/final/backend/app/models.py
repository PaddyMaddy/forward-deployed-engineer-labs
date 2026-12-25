"""Data models shared by ingestion, retrieval, answering and the API."""
from __future__ import annotations

from pydantic import BaseModel, Field


class Principal(BaseModel):
    """Who is asking. At first it comes from dev headers; with SSO it comes from a validated Entra ID token."""
    user: str
    tenant: str
    groups: list[str] = []
    roles: list[str] = []


class Chunk(BaseModel):
    id: str                      # "<doc_id>#<n>"
    doc_id: str
    title: str
    heading: str
    text: str
    tenant: str                  # ACL 1: tenant isolation
    groups: list[str]            # ACL 2: at least one group must match
    classification: str = "internal"
    updated: str = ""


class Hit(BaseModel):
    chunk: Chunk
    score: float                 # fused RRF score
    similarity: float = 0.0      # cosine similarity from the vector search (0 if keyword-only)
    vector_rank: int | None = None
    keyword_rank: int | None = None


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    top_k: int = Field(default=4, ge=1, le=10)
    doc_filter: list[str] | None = None      # optional: only these doc_ids (the UI's filter chips)


class Citation(BaseModel):
    n: int
    doc_id: str
    title: str
    heading: str
    chunk_id: str
    snippet: str


class Answer(BaseModel):
    answer: str
    citations: list[Citation] = []
    abstained: bool = False
    reason: str = ""
    retrieved: int = 0
