# Monitor AI Quality, Latency, Errors and Token Cost: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Grafana, LangSmith, Langfuse, LiteLLM-style router, MLflow, OpenTelemetry, Prometheus, Python as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Watch an AI service like an SRE: quality, latency, errors and cost on one dashboard, with alerts that fire during an incident.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | Pipeline, router, OpenTelemetry set-up and the monitored service |
| `kb/, prompts/, config/` | Knowledge base, prompt, prices |
| `run_lab.py, simulate_day.py` | Runs a simulated day |
| `check_alerts.py, alerts/` | Alert rules and a local evaluator |
| `grafana/, compose.yaml, prometheus.yml` | Dashboard and backends |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Structured Logs and OpenTelemetry GenAI Traces into Grafana", "Cost Monitoring, Model Routing and Graceful Degradation"
- Quality checks

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Docker for the Prometheus / Grafana part.

## Steps (same order as the video)
1. Read the service and the alert rules.
2. Run the lab with --check and read which alerts fire and why.
3. Fix the cache rule and run again.
4. Optional: run Prometheus and Grafana and watch the same incident.

## Expected output
```
served at http://127.0.0.1:9653/metrics
routes: {'primary': 9, 'fallback': 11, 'small': 6, 'cache': 4}
FIRING  error_rate     0.235     (threshold > 0.05)
ok      p95_latency_s  0.019     (threshold > 0.5)
FIRING  cost_usd       0.0084    (threshold > 0.008)
FIRING  quality_mean   0.667     (threshold < 0.85)
```

## Troubleshooting
- Address already in use -> Pick another --port
- quality_mean is 1.0 -> The sample did not hit the weak routes; check sample_every in app/monitored_service.py

## Try it yourself
- Add an alert for the cache share above 10%.
- Sample quality with the LLM judge instead of the grounding check.
- Send the traces to Langfuse through OTLP and compare with Grafana.

## What this lab covers
Watch an AI service like an SRE: quality, latency, errors and cost on one dashboard, with alerts that fire during an incident.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run the lab and check the alerts
3. With Prometheus and Grafana (Docker)

See `CHANGES.md` for what was corrected compared with the first version of these files.
