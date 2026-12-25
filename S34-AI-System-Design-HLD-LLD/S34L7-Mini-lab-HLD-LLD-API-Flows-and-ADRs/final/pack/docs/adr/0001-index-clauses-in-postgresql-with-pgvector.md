---
status: accepted
date: 2027-04-05
decision-makers: Riley Bennett (sample), Paddy (PaddyMaddy)
consulted: Dr. Robin Hart (sample)
informed: Alex Rivera (sample)
---

# Index clauses in PostgreSQL with pgvector and hybrid search

## Context and Problem Statement

About 3,000 product clauses plus riders must be searchable by meaning and by exact terms ("cataract",
"coinsurance"), filtered to one policy. Where should the index live?

## Decision Drivers

* Exact citations at clause level (NFR-02)
* Data location under BAAs (NFR-05)
* No new service for a two-person team

## Considered Options

* PostgreSQL + pgvector in the existing ClaimPilot database server
* A separate managed search service
* Long-context prompts with the whole plan document, no index

## Decision Outcome

Chosen option: "PostgreSQL + pgvector in the existing ClaimPilot database server", because the corpus is small,
hybrid search (full-text + vector) covers both exact and fuzzy questions, and it adds nothing new to run.

### Consequences

* Good, because one database to secure, back up and monitor
* Bad, because fewer ranking features than a dedicated search service; revisit above 100,000 chunks

### Confirmation

Eval: at least 90% correct-clause citations on the 150-question set before go-live.

## Pros and Cons of the Options

### PostgreSQL + pgvector

* Good, because no new service; SQL filters by product and rider are simple

### A separate managed search service

* Good, because richer relevance tuning
* Bad, because another service, contract and BAA review

### Long-context prompts, no index

* Bad, because higher cost per question and less reliable citations
