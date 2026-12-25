# Writing ADRs and Running a GenAI Architecture Review: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match ADR templates as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Write architecture decision records that survive the handover, and run a GenAI architecture review that produces owned, dated findings.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client and project |
| `starter/` | MADR 4.0 template |
| `docs/adr/` | Six decision records and the generated index |
| `review/` | Checklist, option scoring, findings and the review record |
| `tools/` | weighted_score.py, adr_lint.py, adr_index.py |
| `test_adr.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "An HLD with NFRs, AI, Data, Security and Observability Layers" and "API Contracts, Sequence Flows and Agent Boundaries" (HLD and LLD)
- The lecture "Architecture Decisions: Scale, Cost, Residency and Air-Gapped AI" (decision theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the template.
2. Score the hosting options.
3. Write ADR-0002 with its condition.
4. Lint and index the ADRs.
5. Walk the review checklist and log findings.
6. Write the review record. Run `pytest -q`.

## Expected output
```
$ python tools/weighted_score.py review/adr0002_options.csv
1. A: Managed US endpoint with BAA  4.55
2. B: Self-hosted open-weights      3.70
3. C: On-premise air-gapped         3.10
4. D: Provider API without BAA      3.80  EXCLUDED (fails the gate criterion)
$ python tools/adr_lint.py docs/adr
6 ADRs checked: OK
$ python tools/adr_index.py docs/adr
wrote docs/adr/README.md
$ pytest -q
7 passed
```

## Troubleshooting
- adr_lint: chosen option is not one of the considered options -> Copy the option text exactly into `Chosen option: "..."`
- Weights do not add up to 1 -> weighted_score.py refuses; fix the weights column

## Try it yourself
- Supersede ADR-0004 with a new ADR-0007 that splits the adapters into their own service; set ADR-0004's status to 'superseded by ADR-0007' and lint.
- Re-weight the HIPAA criterion to 0.20 and see whether the ranking changes.

## What this lab covers
Write architecture decision records that survive the handover, and run a GenAI architecture review that produces owned, dated findings.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Score the options
2. Lint and index the ADRs
3. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- The review is a 90-minute meeting with sample (fictional) people from the insurer

See `CHANGES.md` for what was corrected compared with the first version of these files.
