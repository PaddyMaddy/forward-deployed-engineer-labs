"""Production store on PostgreSQL + pgvector (same contract as InMemoryStore). Needs a running database:
`docker compose -f db/docker-compose.yml up -d`, then `psql ... -f db/schema.sql`. Not used by the tests."""
from __future__ import annotations

import os

import psycopg
from pgvector.psycopg import register_vector

from .models import Chunk, Principal

HYBRID_SQL = open(os.path.join(os.path.dirname(__file__), "..", "..", "db", "hybrid_search.sql"), encoding="utf-8").read()


class PgVectorStore:
    def __init__(self, embedder, dsn: str | None = None):
        self.embedder = embedder
        self.conn = psycopg.connect(dsn or os.environ["DATABASE_URL"], autocommit=True)
        register_vector(self.conn)

    def upsert(self, chunks: list[Chunk]) -> int:
        vecs = self.embedder.embed([f"{c.title}. {c.heading}. {c.text}" for c in chunks])
        with self.conn.cursor() as cur:
            for c, v in zip(chunks, vecs):
                cur.execute(
                    """INSERT INTO chunks (id, doc_id, title, heading, text, tenant, groups, classification, updated, embedding)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                       ON CONFLICT (id) DO UPDATE SET text = EXCLUDED.text, groups = EXCLUDED.groups,
                           embedding = EXCLUDED.embedding, updated = EXCLUDED.updated""",
                    (c.id, c.doc_id, c.title, c.heading, c.text, c.tenant, c.groups, c.classification, c.updated, v))
        return len(chunks)

    def hybrid(self, p: Principal, query: str, qvec, k: int = 4, doc_filter: list[str] | None = None) -> list[dict]:
        with self.conn.cursor(row_factory=psycopg.rows.dict_row) as cur:
            cur.execute(HYBRID_SQL, {"q": qvec, "text": query, "tenant": p.tenant, "groups": p.groups,
                                     "docs": doc_filter, "k": k, "candidates": 20})
            return cur.fetchall()
