"""Permission-aware retrieval against PostgreSQL + pgvector (the production version of app/store_sqlite.py).

Needs a PostgreSQL 19 server with pgvector and db/schema.sql applied; DATABASE_URL like
postgresql://copilot_app@localhost:5432/copilot. Usage: python db/retrieve_pg.py paddymaddy all-staff,finance "expense policy"
"""
import os
import sys

import numpy as np
import psycopg
from pgvector.psycopg import register_vector

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.embed import embed  # noqa: E402


def search(tenant: str, groups: list[str], query: str, k: int = 3) -> list[tuple]:
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        register_vector(conn)
        with conn.transaction():
            conn.execute("SELECT set_config('app.tenant_id', %s, true), set_config('app.user_groups', %s, true)",
                         (tenant, ",".join(groups)))
            return conn.execute("SELECT id, title, 1 - (embedding <=> %s) AS similarity FROM documents "
                                "ORDER BY embedding <=> %s LIMIT %s", (np.array(embed(query)), np.array(embed(query)), k)).fetchall()


if __name__ == "__main__":
    for row in search(sys.argv[1], sys.argv[2].split(","), sys.argv[3]):
        print(row)
