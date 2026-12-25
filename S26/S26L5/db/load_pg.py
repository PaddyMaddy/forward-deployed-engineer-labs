"""Load data/documents.json into PostgreSQL once, after db/schema.sql. Connect as an administrator: copilot_app can only read.

Usage: ADMIN_DATABASE_URL=postgresql://postgres@localhost:5432/copilot python db/load_pg.py
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import psycopg
from pgvector.psycopg import register_vector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.embed import embed  # noqa: E402

if __name__ == "__main__":
    docs = json.loads((ROOT / "data" / "documents.json").read_text(encoding="utf-8"))
    with psycopg.connect(os.environ["ADMIN_DATABASE_URL"]) as conn:
        register_vector(conn)
        for d in docs:
            conn.execute("INSERT INTO documents (tenant_id, acl_groups, title, content, embedding) VALUES (%s, %s, %s, %s, %s)",
                         (d["tenant_id"], d["acl_groups"], d["title"], d["content"], np.array(embed(d["title"] + " " + d["content"]))))
    print(f"loaded {len(docs)} documents")
