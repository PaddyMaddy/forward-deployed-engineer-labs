"""PostgreSQL + pgvector: vectors next to your relational data, with an HNSW index. Needs PostgreSQL 17/18 with the
vector extension (for example the pgvector/pgvector Docker image) and DATABASE_URL set."""
import os

import psycopg
from pgvector.psycopg import register_vector

from common import embed, load_kb

with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    conn.execute("DROP TABLE IF EXISTS kb")
    conn.execute("CREATE TABLE kb (id text PRIMARY KEY, title text, body text, embedding vector(384))")
    docs = load_kb()
    vecs = embed([f"{d['title']}. {d['text']}" for d in docs])
    with conn.cursor() as cur:
        cur.executemany("INSERT INTO kb VALUES (%s, %s, %s, %s)", [(d["id"], d["title"], d["text"], v) for d, v in zip(docs, vecs)])
    conn.execute("CREATE INDEX ON kb USING hnsw (embedding vector_cosine_ops)")
    rows = conn.execute("SELECT id, title, 1 - (embedding <=> %s) AS score FROM kb ORDER BY embedding <=> %s LIMIT 3",
                        (embed(["my vpn keeps disconnecting all the time"])[0],) * 2).fetchall()
    for r in rows:
        print(r[0], round(r[2], 3), r[1])
