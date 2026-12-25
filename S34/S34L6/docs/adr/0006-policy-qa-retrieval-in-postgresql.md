---
status: proposed
date: 2026-12-18
decision-makers: Riley Bennett (sample), Paddy (PaddyMaddy)
consulted: Dr. Robin Hart (sample)
informed: Alex Rivera (sample)
---

# Answer policy-plan document questions with retrieval over clauses in PostgreSQL (pgvector), phase 2

## Context and Problem Statement

Claims examiners spend time finding the right clause in plan documents and riders. Phase 2 adds a question-answering
assistant. Where should the clause index live, and how do we stop it from inventing clauses?

## Decision Drivers

* Answers must cite clause ids and say "not found" rather than guess
* Reuse what ClaimPilot already runs (DA-02, PostgreSQL)
* HIPAA data location (NFR-07)

## Considered Options

* pgvector in the existing PostgreSQL server, hybrid search (keyword + vector), clause-level chunks
* A separate managed search service
* Long-context prompt with the full plan documents, no retrieval

## Decision Outcome

Chosen option: "pgvector in the existing PostgreSQL server", because the corpus is small (about 3,000 clauses), it
adds no new service, and clause-level chunks make citations exact.

### Consequences

* Good, because one database to back up and secure
* Bad, because search tuning features are fewer than a dedicated search service; revisit above 100,000 chunks

### Confirmation

Phase-2 eval: at least 90% of answers cite the correct clause on a 150-question set; 100% of out-of-policy questions answered "not found".

## Pros and Cons of the Options

### pgvector in PostgreSQL

* Good, because no new service

### Separate managed search service

* Good, because richer ranking features
* Bad, because one more service and BAA review

### Long-context prompt, no retrieval

* Good, because simple
* Bad, because cost per question is higher and citations are less reliable

## More Information

Designed in the policy questions mini-lab.
