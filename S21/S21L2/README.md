# A LangGraph Workflow with Routing and Persistent Checkpoints: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Make a LangGraph workflow durable: routing, retries and checkpoints you can resume, inspect and replay.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `fake_llm.py` | Offline stand-in chat model (RuleChatModel) and get_chat_model() to switch to a real one |
| `requirements.txt` | Packages (minimum versions) |
| `run_tickets.py` | CLI: all / crash / resume / history / replay with a SqliteSaver checkpointer |
| `test_workflow.py` | Tests: routing, retries, crash + resume from a new connection, time-travel fork |
| `workflow.py` | Ticket workflow: classify (structured output), route, specialist nodes, draft reply; RetryPolicy on the technical node |
| `data/` | Five sample tickets (customers labeled sample) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "LangGraph Fundamentals: State, Nodes, Edges and Checkpoints"
- The lecture "Building a ReAct Agent Loop with Planning"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Run the crash, then resume it.
2. Run all tickets.
3. Look at a thread's history.
4. Replay a ticket with a changed category.
5. Run `pytest -q`.

## Expected output
```
$ python run_tickets.py crash T-105
    technical: status API timed out
    technical: status API timed out
    technical: status API timed out
  CRASH: status API timed out
  saved state: category=technical priority=P3 steps=['classify: technical/P3']
  next node to run: ('technical',)
$ python run_tickets.py resume T-105
  resuming T-105 at ('technical',)
  steps: classify: technical/P3 -> technical -> draft_reply
  reply: Hello Acme Retail (sample), thank you for reporting this. Engineering reproduced the error and is working on a fix; we will update you within 4 hours. Your ticket T-105 has priority P3. - PaddyMaddy Support
$ python run_tickets.py all
T-101 We were charged twice for invoice PM-INV-2041 this month. Pl
  steps: classify: billing/P3 -> billing -> draft_reply
  reply: Hello Acme Retail (sample), thank you for reporting this. Billing found a duplicate charge on PM-INV-2041; a refund is queued. Your ticket T-101 has priority P3. - PaddyMaddy Support
T-102 The order API returns 503 errors for every request since 10:
  steps: classify: technical/P1 -> escalate: paged on-call -> draft_reply
  reply: Hello Summit Parts (sample), thank you for reporting this. This is a production outage: the on-call engineer has been paged and will call you within 15 minutes. Your ticket T-102 has priority P1. - PaddyMaddy Support
T-103 Our new team member cannot sign in to the partner portal, MF
  steps: classify: access/P3 -> access -> draft_reply
  reply: Hello Acme Retail (sample), thank you for reporting this. We reset MFA for the user; ask them to sign in again and register the authenticator app. Your ticket T-103 has priority P3. - PaddyMaddy Support
T-104 Can you send me your company brochure?
  steps: classify: other/P4 -> general -> draft_reply
  reply: Hello Summit Parts (sample), thank you for reporting this. We have passed your request to the right team. Your ticket T-104 has priority P4. - PaddyMaddy Support
T-105 already has a checkpoint: skipped
$ python run_tickets.py history T-101
  step  3  next=()  steps_so_far=['classify: billing/P3', 'billing', 'draft_reply']
  step  2  next=('draft_reply',)  steps_so_far=['classify: billing/P3', 'billing']
  step  1  next=('billing',)  steps_so_far=['classify: billing/P3']
  step  0  next=('classify',)  steps_so_far=[]
  step -1  next=('__start__',)  steps_so_far=[]
$ python run_tickets.py replay T-104
  forked from the classify checkpoint with category=billing
  steps: classify: other/P4 -> billing -> draft_reply
  reply: Hello Summit Parts (sample), thank you for reporting this. Billing found a duplicate charge on your invoice; a refund is queued. Your ticket T-104 has priority P4. - PaddyMaddy Support
```

## Troubleshooting
- `invoke(input)` on a finished thread starts a new run -> To continue a stopped run pass None as the input with the same thread_id
- checkpoints.db keeps old runs -> Delete the file to start again; in production use a TTL or a cleanup job
- Multiple processes write the same SQLite file -> Use PostgresSaver (langgraph-checkpoint-postgres) in production

## Try it yourself
- Add a 'refund_check' node after billing.
- Lower max_attempts to 1 and see the crash happen on the first failure.

## What this lab covers
Make a LangGraph workflow durable: routing, retries and checkpoints you can resume, inspect and replay.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
