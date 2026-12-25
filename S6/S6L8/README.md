# Ship a Feature with a Coding Agent Under Human Review Gates: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match AGENTS.md, Claude Code, Claude Code skills/subagents/hooks, GitHub Actions, GitHub Copilot, Google Antigravity, MCP, OpenAI Codex, VS Code, coding agents, pytest as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Ship a feature with a coding agent while humans keep every decision that matters: spec, plan, review and release.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project with a draft spec, gates and hooks: your starting point |
| `final/` | The finished feature with approved spec and plan, tests and changelog |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Running Coding Agents in Terminal, IDE, Cloud and GitHub", "AGENTS.md Memory, MCP Tools and Reusable Skills", "Spec-First Development, AI Code Review and CI Automation"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run `python gates.py` in starter/ and read the four failures.
2. Approve the spec (as the service desk lead).
3. Let your agent plan in plan mode; approve PLAN.md.
4. Let the agent implement with tests first; watch the hooks.
5. Run the gates until all 7 pass.
6. Open the PR; get CI, AI review and a code-owner approval; merge.
7. Approve the production release. In this lab, the publish step in `release.yml` only prints the publish command; in a customer project it uploads the wheel to their package index.

## Expected output
```
(starter) python gates.py
FAIL  1 spec approved by a human         Draft (waiting for the service desk lead)
FAIL  2 agent plan approved by a human   PLAN.md missing
FAIL  3 every requirement has a test     0/4 requirements have tests; missing REQ-1, REQ-2, REQ-3, REQ-4
PASS  4 tests pass                       13 passed in 0.02s
PASS  5 lint clean                       ruff: no problems
PASS  6 no secrets in the tree           no secrets found
FAIL  7 changelog names the spec         SPEC-015 is NOT under [Unreleased]
4 gate(s) failed: fix them before the pull request.

(final) python gates.py
PASS  1 spec approved by a human         Approved by Maddy (service desk lead) on 2026-11-26
PASS  2 agent plan approved by a human   Approved by Paddy on 2026-11-26
PASS  3 every requirement has a test     4/4 requirements have tests
PASS  4 tests pass                       27 passed in 1.31s
PASS  5 lint clean                       ruff: no problems
PASS  6 no secrets in the tree           no secrets found
PASS  7 changelog names the spec         SPEC-015 is under [Unreleased]
Ready for human review (open the pull request).
```

## Troubleshooting
- Gate 5 says ruff not installed -> Install the requirements: `uv pip install -r requirements.txt`
- Gate 6 flags a file -> Remove the secret, rotate it if it was ever committed, use .env (never committed) and a secret store
- The release job starts without approval -> Add required reviewers to the production environment in Settings > Environments

## Try it yourself
- Add REQ-5 (VIP callers notify the duty manager) and take it through every gate.
- Make gate 7 also check that the version in pyproject.toml was bumped.

## What this lab covers
Ship a feature with a coding agent while humans keep every decision that matters: spec, plan, review and release.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Gates at the start
2. Gates at the end
3. GitHub

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Agent implementation and the blocked force push: same reason
- GitHub pull request, CI, reviews, merge and the production deployment approval need a second reviewer account, a code-owner team and GitHub Enterprise environment review...

See `CHANGES.md` for what was corrected compared with the first version of these files.
