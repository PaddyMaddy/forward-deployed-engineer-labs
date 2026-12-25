# Diagnose and Recover a Failing AI System: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Recover a failing AI system the way an FDE does on site: measure, fix one thing at a time, prove the fix under load, and write it up.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The failing system. Work in this folder. |
| `final/` | The recovered system, its tests and the finished RECOVERY_REPORT.md |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "SLOs, Error Budgets, Alerts and a Disaster-Recovery Restore", "Load Testing with k6 and Tuning AI Latency", "Triaging an AI Incident, Rolling Back, Writing the Postmortem"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install k6 for the smoke test.

## Steps (same order as the video)
1. Run `python doctor.py` in starter/.
2. Restore the index with `restore_index.py` (watch which backup it skips).
3. Fix the settings in service.env one at a time; rerun doctor.py after each change.
4. Start the service and run the k6 smoke test.
5. Write your RECOVERY_REPORT.md; compare with final/.
6. Run `pytest -q` in final/.

## Expected output
```
FAIL  index     index unreadable: JSONDecodeError
FAIL  settings  CACHE_TTL=0 disables the cache; MAX_CONCURRENCY=2 queues requests; no retry and no fallback model for provider errors
SKIP  cache, load: fix the index first (restore_index.py)
...
PASS  index     6 articles
PASS  settings  cache on, concurrency ok, fallback configured
PASS  cache     second identical question served from cache
PASS  load      60 requests: errors 0.0%, p95 1.34 s
HEALTHY
```

## Troubleshooting
- doctor.py load check takes long -> MAX_CONCURRENCY=2 queues every request: that is the bug; fix it
- restore_index.py: no valid backup found -> Do not edit MANIFEST.json; copy backups/ again from the exercise files

## Try it yourself
- Add a check for the cache hit ratio under load.
- Upload backups to object storage with versioning (S3 or Azure Blob) and restore from there.

## What this lab covers
Recover a failing AI system the way an FDE does on site: measure, fix one thing at a time, prove the fix under load, and write it up.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Diagnose
2. Recover
3. Prove (two terminals, both in the final folder)
4. Compare and test

See `CHANGES.md` for what was corrected compared with the first version of these files.
