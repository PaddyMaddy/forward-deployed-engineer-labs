# Allowlists, Approvals, Rollback and an OWASP Agentic Red-Team Run: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Secure an agent team the way an enterprise needs: least-privilege tools, human approval for risky steps, rollback, defences against injected instructions, and a repeatable red-team run mapped to OWASP.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "An A2A Hand-Off to an Agent on Another Framework". Work here. |
| `final/agents/guardrails.py` | All guardrails in one place |
| `final/redteam/` | Cases and the harness |
| `final/config/mcp_pins.json` | Reviewed MCP tool fingerprint |
| `final/tests/` | 14 tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "An A2A Hand-Off to an Agent on Another Framework" (starts from its final/)
- AI security, guardrails

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the guardrails.
2. Run with approval and decline it.
3. Run, approve and roll back.
4. Run the red team and read the report.
5. Run the tests.

## Expected output
```
11/11 cases ended as expected
$ pytest -q
14 passed
```

## Troubleshooting
- PolicyViolation ASI04 on every run -> You changed the MCP server's tools: review the change, then update config/mcp_pins.json with the new fingerprint
- The graph does not stop for approval -> interrupt() needs a checkpointer and a thread_id in the config
- ExceptionGroup instead of PolicyViolation -> Errors inside the MCP client's task group are grouped; run.run() unwraps them

## Try it yourself
- Add a case for an over-long work note (denial of wallet) and a guard for it.
- Send approvals to Microsoft Teams or Slack instead of the terminal.

## What this lab covers
Secure an agent team the way an enterprise needs: least-privilege tools, human approval for risky steps, rollback, defences against injected instructions, and a repeatable red-team run mapped to OWASP.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Approvals and rollback
3. Red team
4. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
