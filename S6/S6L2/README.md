# Running Coding Agents in Terminal, IDE, Cloud and GitHub: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Claude Code, OpenAI Codex, Google Antigravity, GitHub Copilot, VS Code as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Use four kinds of coding agents on one task, each with a safe permission mode, and judge the results with the same tests.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project before the task, with AGENTS.md, TASK.md and the settings for Claude Code, Codex and the Copilot cloud agent |
| `final/` | The project after the task (what the agents should end with), plus tests for the config checker |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Git and Python from the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama"
- Accounts for the agents you want to try (check each vendor's current plans and limits)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install the agents you want to compare (see COMMANDS.md); sign in with your own account.

## Steps (same order as the video)
1. Run the tests in `starter/` (5 pass).
2. Read the three settings files and run `python check_agent_configs.py`.
3. Give TASK.md to Claude Code in plan mode; approve the plan; let it implement.
4. Give the same task to Codex in workspace-write with on-request approvals.
5. Try Antigravity in planning mode and the Copilot cloud agent from a GitHub issue (optional).
6. Compare each result with `final/` and run `pytest -q`.

## Expected output
```
PASS  Claude Code: starts in a safe mode            defaultMode=plan
PASS  Claude Code: .env is denied                   4 deny rules
PASS  Claude Code: push needs a human               git push in ask/deny
PASS  Codex: sandbox is not full access             sandbox_mode=workspace-write
PASS  Codex: asks before leaving the sandbox        approval_policy=on-request
PASS  Codex: no network in the sandbox              network_access=False
PASS  Copilot: job is named copilot-setup-steps     copilot-setup-steps
PASS  Copilot: token is read-only                   {'contents': 'read'}
PASS  Copilot: timeout at most 59 minutes           timeout-minutes=15
PASS  AGENTS.md: has test command                   AGENTS.md
10/10 checks passed

(final/) pytest -q tests/test_rules.py
...............                                                          [100%]
15 passed in 0.04s
```

## Troubleshooting
- The agent edits files without asking -> Check the mode: Claude Code shows it at the bottom of the prompt; Codex shows it in /permissions
- Copilot ignores copilot-setup-steps.yml -> The file must be on the default branch and the job must be named copilot-setup-steps
- An agent wants to read .env -> That is what the deny rule is for; never move secrets into files agents can read

## Try it yourself
- Ask each agent the same follow-up: 'add a test for exactly 50 affected users' and compare the diffs.
- Set Codex to read-only and see what it can still do.

## What this lab covers
Use four kinds of coding agents on one task, each with a safe permission mode, and judge the results with the same tests.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Check the project and the agent settings
2. Claude Code (terminal)
3. OpenAI Codex CLI
4. Check the result
5. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
