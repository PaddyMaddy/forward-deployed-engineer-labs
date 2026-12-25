"""Vector stores with permission filtering. LocalVectorStore keeps vectors in memory (tests, offline run);
PgVectorStore runs the same operations on PostgreSQL + pgvector (schema.sql). Both filter by access group
INSIDE the search, before ranking, so a document the user may not read can never reach the prompt."""
from __future__ import annotations

import math
import os
from dataclasses import dataclass, field


@dataclass
class Chunk:
    id: str
    text: str
    meta: dict
    vector: list[float] = field(default_factory=list, repr=False)


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b)) / ((math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))) or 1.0)


class LocalVectorStore:
    def __init__(self):
        self.rows: dict[str, Chunk] = {}

    def upsert(self, chunks: list[Chunk]) -> None:
        for c in chunks:
            self.rows[c.id] = c

    def delete(self, ids: list[str]) -> None:
        for i in ids:
            self.rows.pop(i, None)

    def ids_with_sha(self) -> dict[str, str]:
        return {c.id: c.meta["sha"] for c in self.rows.values()}

    def search(self, vector: list[float], k: int, groups: list[str]) -> list[tuple[Chunk, float]]:
        allowed = [c for c in self.rows.values() if c.meta["access"] in groups]          # pre-filter
        return sorted(((c, cosine(vector, c.vector)) for c in allowed), key=lambda x: x[1], reverse=True)[:k]


class PgVectorStore:
    """PostgreSQL 18 or 19 + pgvector 0.8.7 (schema.sql). Needs DATABASE_URL, e.g. postgresql://paddy@localhost:5432/copilot"""

    def __init__(self, dsn: str | None = None):
        import psycopg
        from pgvector.psycopg import register_vector
        self.conn = psycopg.connect(dsn or os.environ["DATABASE_URL"], autocommit=True)
        register_vector(self.conn)

    def upsert(self, chunks: list[Chunk]) -> None:
        import numpy as np
        with self.conn.cursor() as cur:
            cur.executemany(
                """INSERT INTO kb_chunks (id, doc_id, title, access, updated, sha, text, embedding)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                   ON CONFLICT (id) DO UPDATE SET text = EXCLUDED.text, sha = EXCLUDED.sha, access = EXCLUDED.access,
                       updated = EXCLUDED.updated, title = EXCLUDED.title, embedding = EXCLUDED.embedding""",
                [(c.id, c.meta["doc_id"], c.meta["title"], c.meta["access"], c.meta["updated"], c.meta["sha"], c.text,
                  np.array(c.vector, dtype=np.float32)) for c in chunks])

    def delete(self, ids: list[str]) -> None:
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM kb_chunks WHERE id = ANY(%s)", (ids,))

    def ids_with_sha(self) -> dict[str, str]:
        with self.conn.cursor() as cur:
            return dict(cur.execute("SELECT id, sha FROM kb_chunks").fetchall())

    def search(self, vector: list[float], k: int, groups: list[str]) -> list[tuple[Chunk, float]]:
        import numpy as np
        with self.conn.cursor() as cur:
            rows = cur.execute(
                """SELECT id, text, doc_id, title, access, updated, sha, 1 - (embedding <=> %s) AS score
                   FROM kb_chunks WHERE access = ANY(%s) ORDER BY embedding <=> %s LIMIT %s""",
                (np.array(vector, dtype=np.float32), groups, np.array(vector, dtype=np.float32), k)).fetchall()
        return [(Chunk(r[0], r[1], {"doc_id": r[2], "title": r[3], "access": r[4], "updated": str(r[5]), "sha": r[6]}), r[7]) for r in rows]


def get_store():
    return PgVectorStore() if os.getenv("DATABASE_URL") else LocalVectorStore()
