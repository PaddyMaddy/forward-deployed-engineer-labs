# A Go-Live Checklist, Rollback Plan and Incident Drill: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Runbook templates as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Decide go-live on evidence, be ready to roll back in minutes, and rehearse an incident before it happens.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client |
| `golive/` | Checklist and go-live day plan |
| `runbooks/` | Rollback plan and incident response |
| `drills/` | Incident drill record |
| `data/` | Day-1 registrations (sample data) |
| `tools/` | readiness.py, reconcile.py |
| `test_golive.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Writing UAT Scenarios and Triaging Defects"
- The lecture "Go-Live and Hypercare: Readiness, Rollback and Stabilization"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the checklist; run readiness.
2. Read the rollback plan.
3. Read the drill record.
4. Run the reconciliation and explain each difference.
5. Run `pytest -q`.

## Expected output
```
$ python tools/readiness.py golive/go_live_checklist.csv 2027-03-17
Mandatory items done: 18/19 (94.7%)
  BLOCKING GL-19 ServiceNow assignment group 'ClaimPilot' created - Casey Nguyen (sample) (due 2027-03-19)
  open (not blocking) GL-20 Go-live note to the mailroom (no change for them) - Chris Walker (sample)
  open (not blocking) GL-21 Claimant FAQ updated on the website - Alex Rivera (sample)
NO-GO until the blocking items are done
$ python tools/reconcile.py data/claimpilot_registered_2027-03-22.csv data/coreclaims_export_2027-03-22.csv
ClaimPilot registered 40; CoreClaims has 39 with a ClaimPilot reference and 1 manual
missing in CoreClaims: ['cp-2027-0322-0017']
unknown references in CoreClaims: none
amount mismatches: [('cp-2027-0322-0023', '21800.00', '52400.00')]
duplicate claim numbers: none
DIFFERENCES TO EXPLAIN
$ pytest -q
2 passed
```

## Troubleshooting
- Readiness says NO-GO -> Expected on 17 March: GL-19 is open. Set it to Done with evidence and run again

## Try it yourself
- Your task from the video: add a rollback trigger of your own to the plan, with its signal, threshold and owner. Then make a claim number appear twice in the day-one export, run the reconciliation and write down what you would do before the day closes.
- Write a rollback trigger for model latency and add it to the plan.
- Run the drill again with the scenario 'PolicyAdmin returns the wrong member list'.

## What this lab covers
Decide go-live on evidence, be ready to roll back in minutes, and rehearse an incident before it happens.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Readiness
2. Reconciliation
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- The production-readiness review is a meeting with sample people at the insurer
- Casey Nguyen (sample) creating the group in the insurer's own ServiceNow instance is part of the simulated review

See `CHANGES.md` for what was corrected compared with the first version of these files.
