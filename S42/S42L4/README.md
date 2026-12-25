# Load Testing with k6 and Tuning AI Latency: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Measure before you tune: load test an AI service with k6, read p95 and errors against the SLO, cut latency with caching and model choice, and size replicas for a peak.

## What's inside
| Folder / file | What it is |
|---|---|
| `analyze.py` | Compares k6 runs, finds capacity, plans replicas |
| `app.py` | Ask PaddyMaddy answer service (FastAPI, Prometheus metrics, fake model, cache, retries and fallback) |
| `kb.json` | Knowledge-base articles (sample data) |
| `pyproject.toml` | pytest settings |
| `k6/` | k6 load test (ramping users, SLO thresholds) |
| `results-sample/` | Real k6 summary: baseline run |
| `tests/` | Tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "SLOs, Error Budgets, Alerts and a Disaster-Recovery Restore" (the service and its SLOs)
- k6 installed (winget install k6, brew install k6, or the release archive)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install k6 (https://grafana.com/docs/k6/latest/set-up/install-k6/) and create a `results` folder.

## Steps (same order as the video)
1. Start the baseline service and run `k6/load.js`.
2. Restart with the cache and the small model and run it again.
3. Run `k6/stress.js` to find the capacity of one replica.
4. Compare runs and plan replicas with `analyze.py`.
5. Try two workers; then Redis if you have Docker.
6. Run `pytest -q` (uses the real k6 summaries in `results-sample/`).

## Expected output
```
run             req/s   p95 ms   avg ms  failed  cache  SLO (p95<2s, <1% errors)
baseline          7.0     4436     3505    0.0%     0%  MISSED
tuned            27.5      336      130    0.0%    56%  met
   10 req/s -> p95   337 ms  ok
   20 req/s -> p95   341 ms  ok
   30 req/s -> p95   919 ms  ok
   40 req/s -> p95  2757 ms  BREAKS the SLO
capacity of one replica (cache misses): 30 req/s
plan for a 120 req/s peak at 56% cache hits: 52.8 req/s reach the model -> 3 replicas (70% headroom rule, minimum 2); about 15.8 requests in flight
```

## Troubleshooting
- k6: connection refused -> Start the service first, on the port in BASE_URL (default 9941)
- Your numbers differ from the video -> Load results depend on the machine; compare runs on the same machine only
- In the summary JSON a threshold shows true -> In a --summary-export file true means the threshold was crossed (failed)

## Try it yourself
- Your task from the video: run the capacity plan for a peak of 200 requests a second, first with the measured hit ratio of 0.56, then with 0.30. Write down both replica counts and one sentence on why a shared cache matters.
- Lower TOP_K to 1 and measure the effect on latency.
- Add a soak test: 20 users for 30 minutes, and watch memory.

## What this lab covers
Measure before you tune: load test an AI service with k6, read p95 and errors against the SLO, cut latency with caching and model choice, and size replicas for a peak.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Baseline (two terminals)
2. Tuned
3. Capacity
4. Two replicas and Redis (optional)
5. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
