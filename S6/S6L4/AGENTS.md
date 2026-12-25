# AGENTS.md

Ticket triage library and tools for the PaddyMaddy service desk. Read by Codex, Copilot, Antigravity and (through
CLAUDE.md) Claude Code, so every agent gets the same project memory.

## Project map
- `triage/rules.py`: categorize(), prioritize(), triage(): pure functions, no I/O
- `mcp_server/tickets_server.py`: MCP server that exposes the sample ticket queue to agents (read only)
- `data/tickets.json`: sample tickets (fictional PaddyMaddy data)
- `tests/`: pytest; one test file per module

## Commands
- Install: `uv pip install -r requirements.txt`
- Test: `pytest -q` (must be green before you say a task is done)
- Lint: `ruff check .`
- Release notes: use the `release-notes` skill (Claude Code) or run `python .claude/skills/release-notes/scripts/release_notes.py`

## Conventions
- Python 3.13, type hints everywhere, f-strings, `pathlib`.
- Tests first. Parametrize cases instead of copying tests.
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `docs:` ...).

## Boundaries (enforced by hooks, not only written here)
- Never read or edit `.env` files or anything under `secrets/`.
- Never edit `.github/workflows/` without a human asking for it.
- Never push, force-push or delete branches; a human opens the pull request.
