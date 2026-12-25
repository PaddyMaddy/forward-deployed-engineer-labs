# Structured Logs and OpenTelemetry GenAI Traces into Grafana: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match OpenTelemetry, Prometheus, Grafana as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Make an AI service observable: OpenTelemetry GenAI traces and metrics, logs that link to traces, Prometheus metrics and a Grafana dashboard.

## What's inside
| Folder / file | What it is |
|---|---|
| `app/` | Pipeline, OpenTelemetry set-up and the instrumented calls |
| `kb/, prompts/` | Knowledge base and prompt |
| `run_traffic.py` | Practice traffic and a metric summary |
| `compose.yaml, otel-collector.yaml, prometheus.yml` | Backends: dev all-in-one, production collector, Prometheus scrape |
| `queries.promql, grafana/` | PromQL and the dashboard |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Prompt Versioning and Tracing with Langfuse, MLflow, LangSmith"
- Linux and Docker basics for the Grafana part

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the Grafana part install Docker Desktop (or Docker Engine) with Compose.

## Steps (same order as the video)
1. Run the console traffic and read one trace and its log line.
2. Serve /metrics and look at the GenAI histograms.
3. Start the Grafana stack and send OTLP traffic.
4. Open the dashboard and follow an error from metric to trace to log.

## Expected output
```
{"name": "retrieval kb", ..., "attributes": {"gen_ai.operation.name": "retrieval", "gen_ai.data_source.id": "kb", "app.retrieval.ids": ["KB-001", "KB-008"]}, ...}
{"name": "chat gpt-5.4-mini", ..., "kind": "SpanKind.CLIENT", ..., "attributes": {"gen_ai.operation.name": "chat", "gen_ai.provider.name": "openai", "gen_ai.request.model": "gpt-5.4-mini", ..., "gen_ai.usage.input_tokens": 205, "gen_ai.usage.output_tokens": 70}, ...}
{"ts": "...", "level": "INFO", "logger": "pm.helpdesk", "msg": "answered", "service": "pm-helpdesk", "trace_id": "384df5717e31bc5f86e92422c727d810", "span_id": "ee3283cf6904183d", "event": "answer", "kb_ids": ["KB-001", "KB-008"], "model": "gpt-5.4-mini", "input_tokens": 205, "output_tokens": 70}
...
{"ts": "...", "level": "ERROR", "logger": "pm.helpdesk", "msg": "llm call failed", ..., "event": "llm_error", "error_type": "500", "kb_ids": ["KB-002", "KB-001"]}
--- metrics captured
gen_ai.client.operation.duration [all] count=8 sum=0.254
gen_ai.client.operation.duration [error.type=500] count=2 sum=0.01
gen_ai.client.token.usage [gen_ai.token.type=input] count=8 sum=1296
gen_ai.client.token.usage [gen_ai.token.type=output] count=8 sum=446
helpdesk.requests [outcome=ok] value=8
helpdesk.requests [outcome=error, error.type=500] value=2
(trace and span ids, timestamps and durations differ on every run)
```

## Troubleshooting
- No metrics in Grafana -> Check OTEL_EXPORT=otlp and that port 4318 is reachable; metrics are exported every 10 s
- Prompt text appears in traces -> Content capture is opt-in: unset OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT, or strip it in the collector (attributes processor)
- Metric names differ from the queries -> The OTLP-to-Prometheus translation may add or drop unit suffixes; check the names in Grafana Explore

## Try it yourself
- Add gen_ai.conversation.id to the spans.
- Add a panel for cost (see the lecture "Monitor AI Quality, Latency, Errors and Token Cost").
- Turn on content capture for one test run and see why it stays off in production.

## What this lab covers
Make an AI service observable: OpenTelemetry GenAI traces and metrics, logs that link to traces, Prometheus metrics and a Grafana dashboard.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Console and Prometheus (no Docker)
3. Grafana stack (Docker)
4. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
