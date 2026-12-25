# ClaimPilot: Low-Level Design (LLD)

| | |
|---|---|
| Document | LLD v1.0, Dec 17, 2026 (pairs with HLD v1.0) |
| Author | Paddy (Lead FDE, PaddyMaddy) |
| Files | `api/claimpilot-openapi.yaml`, `db/schema.sql`, `diagrams/seq_*.mmd`, `config/agent_policy.yaml` |

## 1. API contracts
The contract is `api/claimpilot-openapi.yaml` (OpenAPI 3.2.0). Design rules:
- Resources are nouns (`/claims`, `/review-tasks`); actions that change state are sub-resources (`/decision`, `/registration`).
- Every POST needs `Idempotency-Key`; a replay with the same key and body returns the first answer, a different body returns 409.
- Concurrency: `GET /claims/{id}` returns an `ETag`; decisions send `If-Match`; a stale ETag gets 412.
- Errors are `application/problem+json` (RFC 9457) with a `type` URI and `errors[].pointer` for field problems.
- Scopes: `claims.submit` (ingestor), `claims.register` (worker), `claims.read`, `review.write` (reviewers).
- Money is a string with two decimals (`"48250.00"`), never a float.

| operationId | Caller | Used in |
|---|---|---|
| submitClaim | Ingestor | seq_happy_path |
| listClaims | Ops dashboard | seq_coreclaims_unavailable |
| getClaim | Review workbench | seq_low_confidence_review |
| getExtraction | Review workbench | seq_low_confidence_review |
| listReviewTasks | Review workbench | seq_low_confidence_review |
| submitReviewDecision | Review workbench | seq_low_confidence_review |
| registerClaim | Worker | all three |
| getRegistration | Worker, dashboard | seq_happy_path |
| liveness, readiness | Platform probes | not in sequences |

## 2. Database schema
`db/schema.sql` (PostgreSQL 18; loads into SQLite for tests). Key choices: one row per extracted field with its
confidence, page, model and prompt version (traceability, NFR-10); `UNIQUE (claim_id, sha256)` stops a document being
stored twice; `claims.version` is the ETag; `audit_events` is append-only (no UPDATE or DELETE grant).

## 3. Claim status (state machine)
```mermaid
stateDiagram-v2
    [*] --> received
    received --> extracting
    extracting --> validated: all checks pass
    extracting --> needs_review: low confidence or rule failed
    extracting --> deficient: mandatory document missing
    extracting --> failed: OCR or schema failure after retry
    deficient --> received: missing documents arrive
    needs_review --> validated: approve or correct
    needs_review --> deficient: query
    needs_review --> rejected: reject
    failed --> needs_review: manual pick-up
    validated --> registering
    registering --> registered
    registered --> [*]
    rejected --> [*]
```
The nine states are the same in the OpenAPI `ClaimStatus` enum and the `claims.status` CHECK constraint
(`tools/check_lld.py` fails if they drift apart).

## 4. Sequence flows
- `diagrams/seq_happy_path.mmd`: mail to registered claim with no human touch.
- `diagrams/seq_low_confidence_review.mmd`: escalation to the stronger model, then a reviewer correction with If-Match.
- `diagrams/seq_coreclaims_unavailable.mmd`: CoreClaims timeouts, retries, circuit breaker, parking queue, one ServiceNow
  incident, replay with the same external reference.

## 5. Agent boundaries
`config/agent_policy.yaml`. The extraction model has **no tools and no write access**; it proposes values, deterministic
code checks and writes. Only AP-05 writes to CoreClaims. Each agent has token, time and escalation limits and a defined
behavior when a limit is hit. Rejections, non-template letters and rule overrides always need a person.

## 6. Failure handling
| # | Failure | Detection | Handling | Claimant / user impact |
|---|---|---|---|---|
| F1 | Model call times out or returns 5xx / 529 | HTTP status, 60 s timeout | Retry twice with jittered backoff (2 s, 6 s); then route to review | None; claim may go to review |
| F2 | Output does not match the schema | JSON Schema validation | One retry with the validation error appended; then `failed` -> review | None |
| F3 | Critical field below 0.90 | Confidence per field | One escalation call; still low -> review task | Reviewer sees only that field |
| F4 | Hallucinated value (not on the cited page) | String-match check of value against page text | Mark field low confidence -> review | None |
| F5 | PolicyAdmin unavailable | 5xx or timeout (10 s) | Retry 3 times; then hold in queue up to 2 h; then review with reason | Delay only |
| F6 | CoreClaims unavailable | SOAP fault or 20 s timeout | Retries, circuit breaker, parking queue, one incident, replay (sequence 3) | Delay only; no duplicates |
| F7 | Duplicate submission (same mail forwarded twice) | Idempotency key; document sha256; rule BR-09 duplicate check | Second submit returns the first claim; duplicate suspected -> review | None |
| F8 | Queue message fails 5 times | Service Bus delivery count | Dead-letter queue; alert; runbook replay | Delay; on-call acts |
| F9 | Prompt injection text in a document | Model has no tools; schema; amount cross-checks | Nothing to exploit; values still checked | None |
| F10 | Cost spike (very long documents) | Token count before the call | Page cap 30 pages per claim to the model; rest summarized by rules | None |
