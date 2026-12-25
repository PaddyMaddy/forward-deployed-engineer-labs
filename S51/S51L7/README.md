# UAT, Go-Live, Hypercare, Handover and the Executive Demo: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Finish an engagement properly: evidence-based go/no-go, hypercare, handover and an executive demo that shows value and control.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "Evals, LLMOps, Monitoring and Cost Control". Work here. |
| `final/uat/` | UAT cases, results, defects (sample) |
| `final/golive/` | Checklist, hypercare, handover, executive demo |
| `final/tools/golive_gate.py` | Go/no-go gate |

## Prerequisites
- The lecture "Evals, LLMOps, Monitoring and Cost Control" (starts from its final/)

## Setup
1. Open a terminal in `final/` (or `starter/` to build it yourself).
2. `uv venv`, activate it, then `uv pip install -r requirements.txt`.

## Steps (same order as the video)
1. Read the UAT evidence.
2. Run the gate and read the reasons.
3. Record accepted risks, run it again.
4. Rehearse the executive demo.
5. Run the checker and the tests.

## Expected output
```
NO-GO:
  - UAT pass rate 90% < 95%
  - 1 open P2 defect(s): DEF-009
...
GO
$ pytest -q
28 passed
```

## Troubleshooting
- Gate says parity 0% -> Run `python scripts/replay_traffic.py shadow` first so the parity log exists

## Try it yourself
- Add an SLO-readiness rule (dashboards and alerts live) to the gate.
- Write the hypercare exit report against BRD goals G1-G4.

## What this lab covers
Finish an engagement properly: evidence-based go/no-go, hypercare, handover and an executive demo that shows value and control.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order.

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- The executive demo meeting with people (Paddy presenting to the board's committee)
- Same meeting (a board member's question, Maddy's answer, the approval)

See `CHANGES.md` for what was corrected compared with the first version of these files.
