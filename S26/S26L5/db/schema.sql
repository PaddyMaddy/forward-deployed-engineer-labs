-- PostgreSQL 19 + pgvector 0.8: tenant isolation enforced by the database, not by the prompt.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE documents (
    id          bigserial PRIMARY KEY,
    tenant_id   text      NOT NULL,
    acl_groups  text[]    NOT NULL DEFAULT '{all-staff}',
    title       text      NOT NULL,
    content     text      NOT NULL,
    embedding   vector(256) NOT NULL
);
CREATE INDEX documents_embedding_hnsw ON documents USING hnsw (embedding vector_cosine_ops);
CREATE INDEX documents_tenant ON documents (tenant_id);

-- Row-level security: every query only sees the rows of the tenant set for this transaction
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON documents
    USING (tenant_id = current_setting('app.tenant_id', true)
           AND acl_groups && string_to_array(current_setting('app.user_groups', true), ','));

-- The application connects as a role that cannot bypass RLS and can only read
CREATE ROLE copilot_app LOGIN PASSWORD NULL NOBYPASSRLS;     -- set the password from your secret store
GRANT SELECT ON documents TO copilot_app;

-- Retrieval, inside one transaction per request:
--   BEGIN;
--   SELECT set_config('app.tenant_id', 'paddymaddy', true), set_config('app.user_groups', 'all-staff,finance', true);
--   SELECT id, title, 1 - (embedding <=> $1) AS similarity FROM documents ORDER BY embedding <=> $1 LIMIT 3;
--   COMMIT;
