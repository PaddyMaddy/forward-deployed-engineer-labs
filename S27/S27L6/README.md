# A Governance Checklist and Data-Flow Record: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Produce the governance pack a customer's risk team will review before go-live: checklist, data-flow record, live evidence and a go/no-go report.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The checklist with two blockers. Start here. |
| `governance/` | Final checklist, data-flow record and supporting documents |
| `evidence/, vendor/` | Evidence files |
| `app/, config/` | The data-protection controls from the lecture "PII Redaction, Retention Jobs and Audit Logs" and the policies |
| `collect_evidence.py, build_record.py` | Live checks and the report |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "PII Redaction, Retention Jobs and Audit Logs"
- Constraints, regulation, responsible AI
- The lectures "An Evaluation Suite with Launch Thresholds Wired into CI", "Monitor AI Quality, Latency, Errors and Token Cost", "PII Guardrails, an AI Threat Model and a Red-Team Run" (evidence)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the data-flow record and the starter checklist.
2. Collect live evidence.
3. Build the report from the starter checklist and read the blockers.
4. Close the blockers and build again.
5. Open the report and its diagram.

## Expected output
```
== starter
EU AI Act                                    done 2  partial 1  todo 0  n/a 1
...
go-live: NOT READY
  BLOCKER NIST-MANAGE: must item is partial (Monitoring, alerts and rollback in production (MANAGE)...)
  BLOCKER SEC-1: must item is todo (Model provider's SOC 2 Type II report reviewed and zero data...)
== final
...
Human oversight                              done 1  partial 0  todo 0  n/a 0
go-live: READY
```

## Troubleshooting
- Evidence file missing -> Every checklist item points to a file; create it or fix the path
- retention mismatch blocker -> The record and config/retention.yaml must agree; fix whichever is wrong

## Start from the beginning
The folders hold the finished files. To close the two blockers yourself, first copy the contents of `starter/` over `governance/`, `vendor/` and `evidence/`.

## Try it yourself
- Change the use case to screening job applicants and re-classify it (Annex III).
- Add a GDPR DPIA item and decide if it is needed.
- Export the report to PDF for the customer.

## What this lab covers
Produce the governance pack a customer's risk team will review before go-live: checklist, data-flow record, live evidence and a go/no-go report.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Evidence and report

See `CHANGES.md` for what was corrected compared with the first version of these files.
