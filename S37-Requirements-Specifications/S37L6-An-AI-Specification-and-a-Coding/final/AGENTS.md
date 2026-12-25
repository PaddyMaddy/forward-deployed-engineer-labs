# AGENTS.md: instructions for coding agents in this repository

- Python 3.13. Run tests with `pytest -q`. Standard library first; ask before adding a dependency.
- Never commit secrets, `.env` files or customer documents. Test data is sample data only.
- Money is `Decimal`, never `float`. Dates are ISO strings in data and `datetime.date` in code.
- Business rules live in `rules/`; the model never decides routing (ADR-0005).
- Every change to prompts, schemas or model ids needs the eval gate: `python evals/run_evals.py` must print `GATE PASS`.
- Keep pull requests small and say in the description which acceptance tests prove the change.
