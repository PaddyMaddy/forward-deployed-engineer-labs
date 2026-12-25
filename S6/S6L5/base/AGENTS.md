# AGENTS.md

Ticket triage library for the PaddyMaddy service desk.

## Commands
- Install: `uv pip install -e ".[dev]"` (or `pip install -e ".[dev]"`)
- Test: `pytest -q` (must pass before you say a task is done)
- Lint: `ruff check .`

## Rules
- Python 3.13, type hints, no new dependencies without asking.
- Write or update tests first; keep `categorize()` behavior unchanged unless the task says so.
- Never read or write `.env` files. Never push; a human opens the pull request.


## Working in parallel
- Every task in TASKS.md has a lane (the files it may change). Stay in it; report anything outside it.
- Each task runs in its own git worktree on branch `agent/<task>`; do not switch branches inside a worktree.
- Do not merge. The orchestrator (or a human) merges green, in-lane branches in the order of TASKS.md.
