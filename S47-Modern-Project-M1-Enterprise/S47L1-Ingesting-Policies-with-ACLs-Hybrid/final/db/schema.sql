-- PostgreSQL 18 + pgvector 0.8: one row per chunk, ACL columns next to the vector.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS chunks (
    id             text PRIMARY KEY,                 -- "<doc_id>#<n>"
    doc_id         text NOT NULL,
    title          text NOT NULL,
    heading        text NOT NULL,
    text           text NOT NULL,
    tenant         text NOT NULL,                    -- ACL 1: tenant isolation
    groups         text[] NOT NULL,                  -- ACL 2: reader groups
    classification text NOT NULL DEFAULT 'internal',
    updated        date,
    embedding      vector(256) NOT NULL,
    tsv            tsvector GENERATED ALWAYS AS (to_tsvector('english', title || ' ' || heading || ' ' || text)) STORED
);

CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw ON chunks USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS chunks_tsv_gin       ON chunks USING gin (tsv);
CREATE INDEX IF NOT EXISTS chunks_tenant_groups ON chunks USING gin (groups);
CREATE INDEX IF NOT EXISTS chunks_tenant        ON chunks (tenant);

-- With a selective ACL filter, let HNSW keep scanning until enough rows pass the WHERE clause (pgvector 0.8+).
-- SET hnsw.iterative_scan = relaxed_order;

-- Defense in depth: row-level security so even a buggy query cannot cross tenants.
ALTER TABLE chunks ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON chunks USING (tenant = current_setting('app.tenant', true));
