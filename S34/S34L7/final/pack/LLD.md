# Policy Q&A assistant: Low-Level Design (LLD)

## API contracts
`api/policy-qa-openapi.yaml`: `askPolicyQuestion` (POST /questions), `getClause` (GET /policies/{policyNo}/clauses/{clauseId}),
`submitAnswerFeedback` (POST /answers/{answerId}/feedback), `startIndexJob` (POST /index-jobs) and `getIndexJob`.
Answers have `status: answered | not_found` and `citations[]` with clause id, document, page and the quoted text.

## Data model
`clauses(id, product_code, clause_id, heading, text, page, version, valid_from, rider_scope, embedding vector(1024))`,
`answers(id, policy_no, question, status, answer, citations JSON, model_id, prompt_version, asked_by, asked_at)`,
`feedback(answer_id, rating, comment, by, at)`. Index: HNSW on embedding, GIN on text for keyword search.

## Sequence flows
`diagrams/seq_ask.mmd`: ask, retrieve, answer, verify citations, open a clause, feedback, and a re-index job.

## Agent boundaries
The answer model has no tools (retrieval is done by the API before the call), no write access, max 6,000 input tokens of
clauses, 800 output tokens, 20 s timeout. On any limit or citation failure the API answers "not found".

## Failure handling
| # | Failure | Detection | Handling |
|---|---|---|---|
| F1 | No clause retrieved above the score threshold | Retrieval score | Answer "not found" without calling the model |
| F2 | Model cites a clause that was not retrieved | Citation check | Answer "not found"; log as eval case |
| F3 | Quote not in the clause text | String match | Answer "not found"; log |
| F4 | PolicyAdmin unavailable (riders unknown) | Timeout 5 s | Answer with product clauses only and a visible warning |
| F5 | Model timeout | 20 s | One retry, then a "try again" message |
| F6 | Index older than 24 h for a changed plan document | Index job report | Alert to the owner; banner in the panel |
