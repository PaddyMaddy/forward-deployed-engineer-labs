# Coding-agent handoff: ClaimPilot normalization and eval harness

You are working in the ClaimPilot repository. Read `AGENTS.md` first. A person reviews your pull request; do not merge.

## Goal
Implement task N-1 (value normalization) so that the eval harness can compare extracted values with the golden set
fairly ("$52,400" and "52400.00" are the same amount).

## Context you need (read these, nothing else is required)
- `AI_Spec_ClaimPilot_v1.0.md` sections 3, 4 and 8 (formats, confidence, eval metrics)
- `schemas/claim_extraction.schema.json` (field names)
- `evals/run_evals.py` (imports `claimpilot.normalize.normalize`)

## Task N-1: `claimpilot/normalize.py`
Public functions (exact signatures):
```python
def normalize_amount(text: str | None) -> Decimal | None
def normalize_date(text: str | None) -> str | None          # ISO YYYY-MM-DD, month-first
def normalize_text(text: str | None) -> str | None
def normalize_code(text: str | None) -> str | None
def normalize(field: str, value: str | None)               # dispatch by field name
```
Behavior: see the docstring examples in the acceptance tests. Amounts: remove $, USD, spaces and thousands separators;
an amount in parentheses is negative; return None for words. Dates: month first (US); 2-digit years are 20xx; invalid
dates return None.

## Acceptance (definition of done)
1. `pytest -q handoff/tests` passes (the tests are given; do not edit them).
2. `python evals/run_evals.py` runs and prints the scorecard.
3. No new dependencies; standard library only; Python 3.13; type hints on public functions.
4. `ruff check` clean if ruff is installed.

## Constraints
- Do not change the schema, the prompts, the thresholds or the golden set.
- No network calls, no API keys, no real customer data in tests.
- Keep the change to `claimpilot/normalize.py` and `claimpilot/__init__.py`.

## When you are unsure
Stop and write the question in the pull request description instead of guessing.
