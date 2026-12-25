# A Typed, Packaged Python Project with uv, mypy and Logging: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Build a small Python package the professional way: uv project, src layout, type-checked with mypy --strict, JSON logs, a CLI command and tests.

## What's inside
| Folder / file | What it is |
|---|---|
| `pyproject.toml` | Project, entry point and tool settings |
| `src/paddymaddy_tickets/` | The package |
| `tests/` | Tests |
| `README.md` | The project's own readme (part of the demo) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- uv from the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama"

## Setup
1. Install uv (see the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama").
2. Open this folder in a terminal and run `uv sync` (creates `.venv` and installs the dev tools).

## Steps (same order as the video)
1. Read `pyproject.toml`.
2. Read `core.py`, `log.py`, `cli.py`.
3. Run `uv run mypy src`.
4. Run `uv run triage "VPN down for all users" --log-level INFO`.
5. Run `uv run pytest -q`.

## Expected output
```
{"time": "2026-11-30T13:39:32", "level": "INFO", "logger": "paddymaddy_tickets.core", "msg": "triaged", "title": "VPN down for all users", "queue": "network", "priority": 2}
queue=network priority=2
```

## Troubleshooting
- `triage` not found -> Use `uv run triage ...` (it runs inside the project's .venv)
- mypy: Library stubs not installed -> Add the stub package it names with `uv add --dev types-...`

## Try it yourself
- Add `ruff check` and `ruff format --check` and fix what they report.
- Add a `--json` output option to the CLI and type it.

## What this lab covers
Build a small Python package the professional way: uv project, src layout, type-checked with mypy --strict, JSON logs, a CLI command and tests.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Create (what the video does from scratch)
2. Use these files

See `CHANGES.md` for what was corrected compared with the first version of these files.
