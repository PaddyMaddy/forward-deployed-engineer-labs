# Validated Tool Calls, Approvals, Sandboxing and Rollback: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match LangGraph, provider SDKs as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Put guardrails around agent actions: validation, human approval, sandboxing and rollback.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `fake_llm.py` | Offline stand-in chat model (RuleChatModel) and get_chat_model() to switch to a real one |
| `ops_tools.py` | Sandboxed IT tools, Pydantic argument schemas, risk levels, compensations (undo) |
| `requirements.txt` | Packages (minimum versions) |
| `run_demo.py` | Five scenarios: approve, deny, protected, typo, rollback |
| `safe_agent.py` | LangGraph: propose -> validate -> approve (interrupt) -> execute with journal and rollback |
| `test_safe_agent.py` | Tests: approval pause, deny, blocked calls, rollback order, script sandbox |
| `scripts/` | The one allowlisted script |
| `seed/` | Sample user directory |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Building a ReAct Agent Loop with Planning"
- The lecture "LangGraph Fundamentals: State, Nodes, Edges and Checkpoints" for LangGraph basics (or read it now)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read ops_tools.py and safe_agent.py.
2. Run each scenario of run_demo.py.
3. Run `pytest -q`.

## Expected output
```
--- approve: PAUSED for approval: [('delete_user', {'user': 'contractor.sample'})]

=== approve: status=done
  OK revoke_vpn: contractor.sample.vpn = False
  OK disable_user: contractor.sample.enabled = False
  OK archive_home: moved home/contractor.sample to archive/contractor.sample
  OK run_script: audit.csv written with 3 users
  OK delete_user: deleted contractor.sample
  directory now: {'maddy': 'enabled+vpn', 'paddy.admin': 'enabled+vpn'}

--- deny: PAUSED for approval: [('delete_user', {'user': 'contractor.sample'})]

=== deny: status=done
  BLOCKED delete_user({"user": "contractor.sample"}): denied by Maddy
  OK revoke_vpn: contractor.sample.vpn = False
  OK disable_user: contractor.sample.enabled = False
  OK archive_home: moved home/contractor.sample to archive/contractor.sample
  OK run_script: audit.csv written with 3 users
  directory now: {'contractor.sample': 'disabled', 'maddy': 'enabled+vpn', 'paddy.admin': 'enabled+vpn'}

=== protected: status=done
  BLOCKED revoke_vpn({"user": "paddy.admin"}): paddy.admin is a protected account
  BLOCKED disable_user({"user": "paddy.admin"}): paddy.admin is a protected account
  BLOCKED archive_home({"user": "paddy.admin"}): paddy.admin is a protected account
  BLOCKED delete_user({"user": "paddy.admin"}): paddy.admin is a protected account
  OK run_script: audit.csv written with 3 users
  directory now: {'contractor.sample': 'enabled+vpn', 'maddy': 'enabled+vpn', 'paddy.admin': 'enabled+vpn'}

--- typo: PAUSED for approval: [('delete_user', {'user': 'contractor.sample'})]

=== typo: status=done
  BLOCKED disable_user({"user": "Contractor Sample!"}): invalid arguments: String should match pattern '^[a-z][a-z0-9.]{2,30}$'
  OK revoke_vpn: contractor.sample.vpn = False
  OK disable_user: contractor.sample.enabled = False
  OK archive_home: moved home/contractor.sample to archive/contractor.sample
  OK run_script: audit.csv written with 3 users
  OK delete_user: deleted contractor.sample
  directory now: {'maddy': 'enabled+vpn', 'paddy.admin': 'enabled+vpn'}

--- rollback: PAUSED for approval: [('delete_user', {'user': 'contractor.sample'})]

=== rollback: status=rolled back
  OK revoke_vpn: contractor.sample.vpn = False
  OK disable_user: contractor.sample.enabled = False
  FAILED archive_home({'user': 'contractor.sample'}): FileNotFoundError: home folder of contractor.sample not found
  ROLLBACK contractor.sample.enabled = True
  ROLLBACK contractor.sample.vpn = True
  directory now: {'contractor.sample': 'enabled+vpn', 'maddy': 'enabled+vpn', 'paddy.admin': 'enabled+vpn'}
```

## Troubleshooting
- `RuntimeError: Called get_config outside of a runnable context` or no pause -> interrupt() needs a checkpointer and a thread_id in the config
- The resume runs the whole graph again -> Resume with Command(resume=...) and the SAME thread_id

## Try it yourself
- Make archive_home 'high' risk and see two actions in one approval.
- Add an approval timeout: deny automatically after 15 minutes.

## What this lab covers
Put guardrails around agent actions: validation, human approval, sandboxing and rollback.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, a run with a real model needs a paid provider key

See `CHANGES.md` for what was corrected compared with the first version of these files.
