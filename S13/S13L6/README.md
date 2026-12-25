# Migrations in Deployments, Canary, Blue-Green and Rollback: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match GitHub Actions; Jenkins and Azure DevOps (overview) as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Change a database and ship a new version while users keep working, and be able to undo it in seconds.

## What's inside
| Folder / file | What it is |
|---|---|
| `migrations/, alembic.ini` | Expand and contract migrations |
| `app_versions.py` | Old, middle and new app code |
| `release.py, setup_lb.py` | Canary and blue-green on an ALB |
| `ROLLBACK.md` | Runbook |
| `.github/workflows/release.yml` | Release workflow |
| `tests/` | 6 tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A GitHub Actions Build, Test, Scan and Deploy Pipeline"
- The lecture "A VPC with Subnets, Security Groups and a Load Balancer" (ALB, target groups)
- SQL basics

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the release part, run moto_server and set AWS_ENDPOINT_URL (COMMANDS.md).

## Steps (same order as the video)
1. Read the three migrations.
2. Upgrade, inspect history, downgrade, upgrade again.
3. Run the migration tests and read why v1 breaks after CONTRACT.
4. Create the practice ALB.
5. Run a failing canary, a good canary and a blue-green with rollback.
6. Read ROLLBACK.md.

## Expected output
```
$ alembic upgrade head
INFO  [alembic.runtime.migration] Running upgrade  -> 0001, v1: tickets table (the app stores a short description)
INFO  [alembic.runtime.migration] Running upgrade 0001 -> 0002, EXPAND: add the new nullable column `summary` and copy existing data. ...
INFO  [alembic.runtime.migration] Running upgrade 0002 -> 0003, CONTRACT: drop the legacy column. ...
$ python release.py canary --env prod --bad-at 25
green  10%  errors 0.2%  p95 410 ms  -> OK
green  25%  errors 4.3%  p95 1240 ms  -> SLO BREACHED
ROLLBACK: 100% back to blue
weights now: {'paddymaddy-prod-blue': 100, 'paddymaddy-prod-green': 0}
$ python release.py canary --env prod
... PROMOTED: green takes 100%
$ python release.py blue-green --env prod --bad-at 100
SWITCHED: 100% green (blue kept warm for instant rollback)
ROLLBACK: switched back to blue in one API call
$ pytest -q
6 passed
```

## Troubleshooting
- sqlite3.OperationalError on ALTER TABLE -> SQLite needs batch mode (render_as_batch=True in env.py, batch_alter_table in migrations)
- alembic: Can't locate revision -> Run it from this folder (alembic.ini) and check down_revision links
- Canary looks healthy but users complain -> Measure what users feel: error rate AND latency per target group, for long enough at each step

## Try it yourself
- Add a CI step that runs upgrade -> downgrade -> upgrade on a copy of the database.
- Use ALB target group stickiness so one user stays on one version during the canary.
- Read metrics from CloudWatch (HTTPCode_Target_5XX_Count per target group) instead of the simulator.

## What this lab covers
Change a database and ship a new version while users keep working, and be able to undo it in seconds.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Migrations
3. Releases (terminal 1: moto_server -p 5000)
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
