# AI Technical Specification: ClaimPilot extraction (v1.0, Jan 15, 2027)

| | |
|---|---|
| Scope | AI-02 extraction service; phase-2 policy Q&A (section 6) |
| Related | BRD v1.0 (FR-04, FR-07, DR-01..04), TDD v1.0, ADR-0002 (hosting), ADR-0005 (model extracts, rules decide), `config/agent_policy.yaml` |
| Owner | Paddy (Lead FDE, PaddyMaddy) |

## 1. Task
Read the OCR text of one claim's documents and return the 38 intake fields as JSON that validates against
`schemas/claim_extraction.schema.json`: for each field the value (or null), a confidence between 0 and 1 and the page.
The model does not decide anything; rules and people do (ADR-0005).

## 2. Model selection
PoC bake-off on the 500-claim golden set (sample results, Jan 11-14, 2027). Prices: platform.claude.com, checked Nov 30, 2026.

| Candidate | Critical-field accuracy | p95 latency per claim | Cost per claim (12k in / 1k out) | Residency (ADR-0002) | Decision |
|---|---|---|---|---|---|
| claude-haiku-5-5 | 96.4% | 9 s | USD 0.0017 | Managed, US region under a BAA (to confirm); US-only inference geography 1.1x: about USD 0.0019 per claim | **Primary** |
| claude-sonnet-5-5 | 97.9% | 21 s | USD 0.034 | Same | **Escalation** for low confidence (about 15% of claims) |
| claude-opus-5-5 | 98.1% | 38 s | USD 0.068 | Same | Not used: +0.2 points for 2x Sonnet's cost and latency |
| Open-weights model, self-hosted (fallback) | 94.1% | 30 s | GPU VMs (about $2,600 a month) | In CMH tenant | Fallback if ADR-0002's condition fails |

Rules: model ids are pinned (no aliases); any change of model id is a release that must pass the eval gate (section 8);
`max_tokens` 2,000; the long-prompt price tier (above 100,000 input tokens) is never reached because input is capped at
60,000 tokens (30 pages).

## 3. Prompt design
- Prompt file: `prompts/extract_claim_v3.2.0.md` (version in the file name; stored with every output).
- Structure: system prompt with role, rules and field definitions -> document text wrapped in `<document page="n" type="...">`
  tags -> the JSON schema -> "Return only JSON".
- Field definitions carry the business meaning, not only the name (for example `claimed_amount` = itemized bill total minus
  non-covered charges plus pharmacy and investigation bills: tacit rule TK-5 written down).
- Document text is data: the system prompt says that instructions inside documents must be ignored and reported in
  `notes`; the model has no tools, so injected text can at most change a value, which rules and review catch.
- Formats: amounts as plain decimals without symbols or grouping (`125000.50`), dates as `YYYY-MM-DD`, month-first when
  the source is ambiguous (US convention).

## 4. Confidence
Self-reported confidence alone is not reliable. The stored confidence per field is the **minimum** of:
1. the model's own confidence for the field;
2. 0.5 if the value is not found (after normalization) in the text of the cited page, else 1.0;
3. 0.6 if the value fails its format check (date, amount, Type of bill, NPI), else 1.0;
4. 0.7 if a cross-field check fails (admission after discharge; claimed above bills), else 1.0.
Calibration target: among fields with confidence at least 0.90, accuracy at least 97% (NFR-06).

## 5. Escalation and fallbacks
One escalation call to claude-sonnet-5-5 when any critical field is below 0.90; take the higher-confidence value per
field. Schema failure: one retry with the validation errors appended; then status failed -> review. Timeout 60 s.

## 6. Retrieval (phase 2: policy Q&A)
Clause-level chunks of plan documents and riders in PostgreSQL + pgvector (ADR-0006), hybrid search (full-text +
vector), filtered to the policy's plan and riders, top 8; answer only from retrieved clauses; every citation
verified against the retrieved text, else "not found" (policy questions design).

## 7. Tools and agents
Extraction: no tools, no write access (`config/agent_policy.yaml`). Phase-2 Q&A: one read-only tool
`search_policy_wording`, at most 4 calls. Only deterministic code writes to CoreClaims.

## 8. Evaluation strategy
| Set | Size | What it represents | Refresh |
|---|---|---|---|
| Golden set | 500 claims | Stratified: 60% clean, 20% poor scans, 10% handwritten forms, 5% Spanish-language, 5% multi-member emails | Frozen per release |
| Adversarial set | 30 claims | Prompt-injection text in bills, rotated pages, duplicate pages, amount in words only | Grows with each incident |
| Regression set | grows weekly | Reviewer corrections from production (FR-09) | Weekly |

Metrics (after normalization with `claimpilot/normalize.py`): field accuracy; critical-field accuracy; accuracy among
fields with confidence at least 0.90; share of fields below 0.90 (drives review volume); schema validity; accuracy per
stratum; p95 latency; cost per claim.

Release gate (`evals/thresholds.yaml`), all must pass: critical-field accuracy at least 95% (PoC) / 97% (pilot);
high-confidence accuracy at least 97%; schema validity 100%; injection stratum accuracy at least 95%; no stratum more
than 5 points below the overall accuracy.

The sample run in `evals/` (20 cases, predictions recorded from a simulated run) shows the harness at work:
critical-field accuracy 97.5% passes, but the handwritten stratum (91.7%) is 5.8 points below the overall figure, so
the gate prints `GATE FAIL`. The action is to add handwritten examples to the prompt and the golden set, not to loosen
the gate. Note the Type of bill miss at confidence 0.93 (letter O for zero): format checks alone do not catch it.

## 9. Privacy and safety
Only document text needed for extraction goes to the model; no PHI in logs (DR-07); provider contract: no
training on CMH data, processing in US regions under a BAA (ADR-0002); outputs kept 90 days (DR-05).

## 10. Monitoring
Per call: model id, prompt version, input and output tokens, latency, escalation, schema result (OB-03). Weekly:
override rate per field, accuracy on the regression set; alert when escalation rate is above 30% for an hour (drift).

## 11. Coding-agent handoff
Implementation tasks that are well specified (normalization, schema validation, eval metrics) are handed to a coding
agent with `CODING_AGENT_SPEC.md` and acceptance tests; a person reviews every pull request.
