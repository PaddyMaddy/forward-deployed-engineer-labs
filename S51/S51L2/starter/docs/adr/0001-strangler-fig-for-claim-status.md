# ADR 0001: Strangle the legacy claim-status capability behind a facade

- Status: Accepted
- Date: 2026-11-14
- Deciders: IT architect, Paddy, CLM-1998 team lead

## Context
CLM-1998 answers claim-status requests slowly and cannot be changed. A big-bang replacement is out of scope and risky.

## Decision
Put a claims facade in front of every status consumer. Route per feature flag: legacy, shadow (call both, answer from
legacy, record differences) or new. Move traffic to the new service only after the parity report stays above 99%.

## Consequences
One extra network hop (about 5-10 ms). Two sources of truth during the migration window; the facade is the only entry.
