# Build, Test, Review and Version a Production-Ready Service: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Git, GitHub, Python, pytest as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Take a small service through the full engineering loop: tests with a coverage gate, lint, review, CI and a versioned release.

## What's inside
| Folder / file | What it is |
|---|---|
| `src/ticket_summary/` | The service |
| `tests/` | Tests |
| `pyproject.toml` | Dependencies and tool settings (coverage gate 90%) |
| `.github/` | CI workflow and PR template |
| `CHANGELOG.md` | Release notes |
| `REVIEW_CHECKLIST.md` | What a reviewer checks |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "A Typed, Packaged Python Project with uv, mypy and Logging", "Branches, Merge vs Rebase, Pull Requests, Reviews and Releases", "pytest Fixtures, Mocking and API Regression Tests"

## Setup
1. Install uv (see the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama").
2. Run `uv sync` in this folder.

## Steps (same order as the video)
1. Run the tests and lint.
2. Start the service and try `/docs`.
3. Push to a GitHub repository and open a PR; let CI run.
4. Review with the checklist, merge, bump the version, update the changelog, tag.

## Expected output
```
$ uv run pytest -q
....                                                                     [100%]
================================ tests coverage ================================
_______________ coverage: platform linux, python 3.13.18-final-0 _______________

Name                             Stmts   Miss  Cover   Missing
--------------------------------------------------------------
src/ticket_summary/__init__.py       1      0   100%
src/ticket_summary/main.py          25      0   100%
--------------------------------------------------------------
TOTAL                               26      0   100%
Required test coverage of 90% reached. Total coverage: 100.00%
4 passed in 0.47s
$ uv run ruff check .
All checks passed!
$ uv run ruff format --check .
8 files already formatted
```

## Troubleshooting
- Coverage below 90% fails the run -> Add tests for the missing lines listed under 'Missing'
- ruff format --check fails -> Run `uv run ruff format .` and commit the result

## Try it yourself
- Add a `/summary/csv` endpoint and keep coverage above 90%.
- Add `uv run mypy src` to the CI job.

## What this lab covers
Take a small service through the full engineering loop: tests with a coverage gate, lint, review, CI and a versioned release.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Build and test
2. Run
3. Release

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Pull request, CI run, second-person review and GitHub release need a hosted GitHub repository with Actions and a second reviewer account, which we do not have

See `CHANGES.md` for what was corrected compared with the first version of these files.
