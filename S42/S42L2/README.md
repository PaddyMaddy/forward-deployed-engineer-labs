# SLOs, Error Budgets, Alerts and a Disaster-Recovery Restore: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Prometheus, Grafana, cloud backups as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Turn reliability goals into numbers: SLOs, an error budget, burn-rate alerts that page only when it matters, and a restore drill that proves your backups.

## What's inside
| Folder / file | What it is |
|---|---|
| `DR_PLAN.md` | Disaster-recovery plan: RTO, RPO, restore steps |
| `app.py` | Ask PaddyMaddy answer service (FastAPI, Prometheus metrics, fake model, cache, retries and fallback) |
| `backup.py` | Online SQLite backup with a checksum manifest |
| `burn_replay.py` | Replays 30 days of traffic through the alerts |
| `gen_rules.py` | Generates Prometheus rules from slo.yaml |
| `kb.json` | Knowledge-base articles (sample data) |
| `make_db.py` | Creates the feedback database (sample data) |
| `pyproject.toml` | pytest settings |
| `questions.json` | Questions users ask (sample data) |
| `requirements.txt` | Packages |
| `restore_drill.py` | DR drill: back up, lose, restore, verify, measure |
| `slo.yaml` | SLO definitions and burn-rate alert policy |
| `slo_calc.py` | Error budget, burn rate and SLI maths; reads /metrics |
| `traffic.py` | Sends a burst of questions to the running service |
| `grafana/` | Grafana dashboard (import JSON) |
| `prometheus/` | Prometheus scrape and rule configuration |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Build, Test, Review and Version a Production-Ready Service" (FastAPI service, tests)
- The lecture "Reliability Engineering: SLIs, SLOs, Error Budgets and DR" (SLIs, SLOs, error budgets)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read `app.py` and `slo.yaml`.
2. Run `python slo_calc.py budget`.
3. Generate the rules with `python gen_rules.py > prometheus/slo-rules.yml`.
4. Replay a month with `python burn_replay.py`.
5. Start the service with a 3% model failure rate, send traffic, and read the SLI with `slo_calc.py scrape`.
6. Optional: load `prometheus/` and `grafana/` into Prometheus and Grafana.
7. Run the restore drill.
8. Run `pytest -q`.

## Expected output
```
day 12 14:20  FIRING   page   14.4x over 1h  (burn now 17.5x)
day 12 14:45  RESOLVED page   14.4x over 1h  (after 25 min)
day 22 18:25  FIRING   ticket 1x over 3d  (burn now 1.0x)
day 24 02:40  RESOLVED ticket 1x over 3d  (after 1935 min)
month: 3,888,672 answers, 7,091 failed, availability 99.818%, budget remaining 63.5%

requests=400 bad=14 availability=96.5000% under_2s=100.00%
burn rate now=7.0x -> at this rate the 30-day error budget is gone in 4.3 days

DRILL PASSED
```

## Troubleshooting
- `slo_calc.py scrape` shows 0 requests -> Send traffic first, and scrape the same port the service listens on
- Port 9931 already in use -> Pick another port for both commands
- Prometheus cannot reach the service from Docker -> Use host.docker.internal (Docker Desktop) or the host IP in prometheus.yml

## Try it yourself
- Change the objective to 99.9% and regenerate the rules: how much faster does the fast-burn alert fire on day 12?
- Add a latency burn-rate alert using the 2 s histogram bucket.

## What this lab covers
Turn reliability goals into numbers: SLOs, an error budget, burn-rate alerts that page only when it matters, and a restore drill that proves your backups.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Error budget and alerts
3. Live SLI (two terminals)
4. Windows PowerShell: start the service
5. Prometheus and Grafana in Docker (optional)
6. DR drill and tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Prometheus rules page
- Prometheus alerts page, AnswerErrorBudgetBurn pending then firing: needs 6 h of failing traffic for the 6h window
- Grafana dashboard import
- Grafana panels with 30 days of data that a lab Prometheus does not have
- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Azure Database for PostgreSQL point-in-time restore: billed managed database

See `CHANGES.md` for what was corrected compared with the first version of these files.
