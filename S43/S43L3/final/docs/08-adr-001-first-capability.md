# ADR-001: Interest calculation is the first capability to modernize

- Status: accepted (Head of Card Operations, sample client; PaddyMaddy FDE team)
- Context: see docs/07-modernization-strategy.md (scores) and docs/03-discovery-notes.md (F-1 to F-8).
- Decision: rebuild interest calculation (CBACT04C, job INTCALC step 15) as a service, behind a strangler router,
  keeping the legacy batch as system of record until two clean parallel-run cycles.
- Consequences: we must reproduce truncation, DEFAULT fallback and 0.00 transactions exactly (BR-1 to BR-5) until
  the business decides to change them; posting (CBTRN02C) keeps writing the transaction file the rebuilt service reads.
- Revisit when: Q-2 (truncation policy) is answered, or the parallel run shows unexplained differences.
