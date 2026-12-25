# Spec-First Development, AI Code Review and CI Automation: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match GitHub Actions, pytest, coding agents as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Drive a coding agent with a spec: requirements first, tests from requirements, AI review against the spec, CI that enforces it.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | Spec, tests and the agent's first implementation (with bugs) |
| `final/` | The reviewed and fixed version |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "AGENTS.md Memory, MCP Tools and Reusable Skills"
- The lecture "pytest Fixtures, Mocking and API Regression Tests" (pytest)
- The lecture "Build, Test, Review and Version a Production-Ready Service" (CI)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read SPEC.md and the tests.
2. Run spec_trace.py.
3. Run the tests on the agent's first version and read the failures.
4. Read the review comments and fix sla.py (or compare with final/).
5. Run tests, spec trace and lint on final/.
6. Push to GitHub and watch CI and the AI review (optional).

## Expected output
```
(starter) pytest -q
FAILED tests/test_sla.py::test_p3_skips_the_weekend
FAILED tests/test_sla.py::test_p4_five_business_days
FAILED tests/test_sla.py::test_weekend_ticket_starts_monday_0900
FAILED tests/test_sla.py::test_naive_datetimes_are_rejected
4 failed, 20 passed in 0.05s

(final) pytest -q
........................                                                 [100%]
24 passed in 0.03s

REQ-1   OK   test_sla.py::test_p1_four_clock_hours_even_overnight
REQ-2   OK   test_sla.py::test_p2_eight_clock_hours
REQ-3   OK   test_sla.py::test_p3_skips_the_weekend
REQ-4   OK   test_sla.py::test_p4_five_business_days
REQ-5   OK   test_sla.py::test_weekend_ticket_starts_monday_0900
REQ-6   OK   test_sla.py::test_breach_flag
REQ-7   OK   test_sla.py::test_naive_datetimes_are_rejected
REQ-8   OK   test_sla.py::test_unknown_priority
8/8 requirements covered by tests
```

## Troubleshooting
- PytestUnknownMarkWarning: req -> Register the marker in pyproject.toml ([tool.pytest.ini_options] markers)
- The AI review posts nothing -> It posts only with a tool allowed in claude_args; check the workflow permissions (pull-requests: write) and the secret
- CI does not run on the agent's commits -> Commits pushed with the default GITHUB_TOKEN do not trigger workflows; let the agent's app push, or re-run

## Try it yourself
- Add REQ-9 (public holidays from a list) to the spec and watch spec_trace fail until a test exists.
- Replace the Claude review with `@codex review` or Copilot code review and compare the comments.

## What this lab covers
Drive a coding agent with a spec: requirements first, tests from requirements, AI review against the spec, CI that enforces it.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Local checks
2. GitHub (needs a repo and the ANTHROPIC_API_KEY secret)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- The GitHub pull request, AI review (needs the ANTHROPIC_API_KEY secret, which must never be typed or revealed) and CI/ruleset steps need an API key and a second reviewer

See `CHANGES.md` for what was corrected compared with the first version of these files.
