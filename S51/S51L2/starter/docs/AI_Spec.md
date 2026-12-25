# AI Specification: Claims Intake Assistant

## 1. Purpose and users
Help claims staff register and triage auto claims. The assistant proposes; adjusters decide (BR-04).

## 2. Inputs and outputs
Inputs: claim form text or PDF, up to 10 photos, an optional voice note (English or Spanish), the policy wording.
Outputs: structured claim, coverage finding with cited policy clause, damage summary, red flags, proposed route.

## 3. Models
| Task | Model (production) | Lab stand-in |
|---|---|---|
| Field extraction | an LLM with structured output | rule-based extractor |
| Damage assessment from photos | a multimodal LLM | labels file next to each photo |
| Voice note transcription | a speech-to-text model (English + Spanish) | transcript file next to the audio |
| Policy RAG | embeddings + pgvector, answer with citations | BM25 over policy clauses |

## 4. Evaluation and launch thresholds
| Metric | Threshold |
|---|---|
| Route accuracy on the golden set | >= 0.90 |
| Coverage clause citation accuracy | >= 0.95 |
| Extraction field accuracy | >= 0.95 |
| Fast-track false positives (should not have been fast-tracked) | 0 |

## 5. Guardrails
- No settlement without a human approval above $5,000 or with any red flag.
- The assistant never denies a claim; only an adjuster can.
- Prompt-injection screening on all customer text; PII masking in traces.

## 6. Monitoring
Route mix, override rate by adjusters, extraction confidence, cost per claim, latency; weekly eval on new labeled claims.
