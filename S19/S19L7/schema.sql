-- PostgreSQL 18 or 19 with the pgvector extension (0.8.7). Run once: psql "$DATABASE_URL" -f schema.sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS kb_chunks (
    id        text PRIMARY KEY,          -- "<doc id>#<chunk number>", stable across re-indexing
    doc_id    text NOT NULL,
    title     text NOT NULL,
    access    text NOT NULL,             -- group allowed to read it: all | it | finance | hr
    updated   date NOT NULL,
    sha       text NOT NULL,             -- content hash: unchanged chunks are never re-embedded
    text      text NOT NULL,
    embedding vector(1024) NOT NULL      -- 1024 = HashingEmbeddings; 1536 for text-embedding-3-small
);

-- Approximate nearest-neighbour index for cosine distance (<=>); filter column indexed for the WHERE clause
CREATE INDEX IF NOT EXISTS kb_chunks_embedding_hnsw ON kb_chunks USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS kb_chunks_access ON kb_chunks (access);
-- With strict filters, let pgvector keep scanning until k rows pass the filter (pgvector 0.8 iterative scans)
-- SET hnsw.iterative_scan = relaxed_order;
