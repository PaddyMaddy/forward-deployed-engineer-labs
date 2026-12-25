# AGENTS.md

Ticket triage library and tools for the PaddyMaddy service desk. Read by Codex, Copilot, Antigravity and (through
CLAUDE.md) Claude Code, so every agent gets the same project memory.

## Project map
- `triage/rules.py`: categorize(), prioritize(), triage(): pure functions, no I/O
- `triage/routing.py`: route() to an assignment group (SPEC-015)
- `gates.py`: local review gates, run before every pull request
- `tests/`: pytest; one test file per module

## Commands
- Install: `uv pip install -r requirements.txt`
- Test: `pytest -q` (must be green before you say a task is done)
- Lint: `ruff check .`
- Gates: `python gates.py` (must pass before a pull request)

## Conventions
- Python 3.13, type hints everywhere, f-strings, `pathlib`.
- Tests first. Parametrize cases instead of copying tests.
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `docs:` ...).

## Boundaries (enforced by hooks, not only written here)
- Never read or edit `.env` files or anything under `secrets/`.
- Never edit `.github/workflows/` without a human asking for it.
- Never push, force-push or delete branches; a human opens the pull request.
