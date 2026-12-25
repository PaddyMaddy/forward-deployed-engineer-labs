# ADR 0003: Keep policy embeddings in PostgreSQL with pgvector

- Status: Accepted
- Date: 2026-11-15
- Deciders: IT architect, data protection officer

## Context
Policy wordings are few (hundreds of clauses) and must stay in the US region with row-level security.

## Decision
Use pgvector in the claims PostgreSQL database instead of a separate vector database.

## Consequences
One database to secure and back up. If clause volume grows past a few million rows we revisit (HNSW limits, cost).
