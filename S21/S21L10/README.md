# Tracing, Debugging and Cost-Tuning Agents with LangSmith: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match LangSmith as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Use traces to debug agents and to make them cheaper without changing their answers.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `agent.py` | Refund agent (create_agent) traced with LangSmith; configs A and B; --buggy |
| `fake_llm.py` | Offline stand-in chat model (RuleChatModel) and get_chat_model() to switch to a real one |
| `local_collector.py` | Local stand-in for the LangSmith ingest API (offline practice) |
| `requirements.txt` | Packages (minimum versions) |
| `test_tracing.py` | Tests: bug visible in the trace, fixed run, cost comparison |
| `trace_report.py` | Run tree and cost table from the saved traces |
| `data/` | Sample orders |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A Task-Automation Agent That Picks Tools and Finishes a Job"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For LangSmith create a free account and an API key; for offline practice use local_collector.py (see COMMANDS.md).

## Steps (same order as the video)
1. Run the buggy version and find the failing run in the trace.
2. Fix the bug and run both configurations.
3. Compare the cost table.
4. Optional: look at the same traces in LangSmith.
5. Run `pytest -q`.

## Expected output
```
$ python agent.py --config A --buggy
T-201: FAILED KeyError: 'so-1002'
T-202: SO-1005 was delivered 40 days ago: outside the 30-day window, no refund.
T-203: SO-1006 is shipped and late: no refund; offered a delivery-fee credit.
T-204: SO-1001 needs a supervisor (USD 4,800 is above USD 2,500).
T-205: Done: refund of USD 875 recorded for SO-1003 (canceled before shipping).
$ python trace_report.py tree 1
trace 1: tags=['config-A', 'buggy']  input="Order so-1002 arrived damaged, I want a refund."
  - chain handle_ticket            72.7 ms  ERROR: During task with name 'tools' and id '7e225638-0ee5-670c-a36e-ee79ad1d
    - chain refund-agent-A           16.2 ms  ERROR: During task with name 'tools' and id '7e225638-0ee5-670c-a36e-ee79ad1d
      - chain model                     3.9 ms
        - llm   RuleChatModel             0.9 ms  tokens 321+6
      - chain ToolCallLimitMiddleware[lookup_order].after_model    0.5 ms
      - chain tools                     5.3 ms  ERROR: KeyError: 'so-1002'
        - tool  lookup_order              1.5 ms  ERROR: KeyError: 'so-1002'
$ python agent.py --config A
T-201: Done: refund of USD 1,250 recorded for SO-1002 (damaged or wrong goods).
T-202: SO-1005 was delivered 40 days ago: outside the 30-day window, no refund.
T-203: SO-1006 is shipped and late: no refund; offered a delivery-fee credit.
T-204: SO-1001 needs a supervisor (USD 4,800 is above USD 2,500).
T-205: Done: refund of USD 875 recorded for SO-1003 (canceled before shipping).
$ python agent.py --config B
T-201: Done: refund of USD 1,250 recorded for SO-1002 (damaged or wrong goods).
T-202: SO-1005 was delivered 40 days ago: outside the 30-day window, no refund.
T-203: SO-1006 is shipped and late: no refund; offered a delivery-fee credit.
T-204: SO-1001 needs a supervisor (USD 4,800 is above USD 2,500).
T-205: Done: refund of USD 875 recorded for SO-1003 (canceled before shipping).
$ python trace_report.py tree 7
trace 7: tags=['config-A']  input="Refund please for SO-1005, wrong size delivered."
  - chain handle_ticket            16.6 ms
    - chain refund-agent-A           16.1 ms
      - chain model                     1.6 ms
        - llm   RuleChatModel             0.7 ms  tokens 322+6
      - chain ToolCallLimitMiddleware[lookup_order].after_model    0.4 ms
      - chain tools                     2.4 ms
        - tool  lookup_order              0.6 ms
      - chain model                     1.3 ms
        - llm   RuleChatModel             0.5 ms  tokens 355+1
      - chain ToolCallLimitMiddleware[lookup_order].after_model    0.3 ms
      - chain tools                     3.4 ms
        - tool  read_refund_policy        0.5 ms
      - chain model                     1.8 ms
        - llm   RuleChatModel             0.7 ms  tokens 443+18
      - chain ToolCallLimitMiddleware[lookup_order].after_model    0.3 ms
$ python trace_report.py costs
config       traces LLM calls tool errors input tok output tok   cost USD USD / 1k tickets
A                 5        17           0      6484        162    0.01459             2.92
A (buggy)         5        14           1      5229        123    0.01169             2.34
B                 5        17           0      1520        162    0.00023             0.05
```

## Troubleshooting
- No traces appear -> LANGSMITH_TRACING must be 'true' and the process must flush before exiting (wait_for_all_tracers())
- 'Run compression is not enabled' warning with the local collector -> Set LANGSMITH_DISABLE_RUN_COMPRESSION=true (the collector does not support compressed uploads)
- Costs show 0 in LangSmith -> LangSmith needs the model name and token usage on the LLM run; set model prices for custom models in the workspace settings

## Try it yourself
- Add a third config that skips read_refund_policy for duplicate charges and compare.
- Tag runs with the customer and filter by it.

## What this lab covers
Use traces to debug agents and to make them cheaper without changing their answers.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Offline practice (two terminals)
2. With LangSmith
3. Test

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
