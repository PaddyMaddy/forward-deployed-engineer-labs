# OpenTelemetry Traces, SLOs and Alerting: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Terraform, AWS, GitHub Actions, OpenTelemetry, Grafana as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Trace an AI product end to end across a queue, define SLOs that match what customers feel, and alert on error-budget burn.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "Terraform on AWS and GitHub Actions Canary Deploys with Rollback". Work here. |
| `final/backend/app/telemetry.py` | OpenTelemetry setup and propagation |
| `final/observability/` | SLOs, alert rules, Collector config |
| `final/scripts/slo_report.py` | SLO report |
| `final/data/requests-sample.csv` | A day of request counts (sample) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Terraform on AWS and GitHub Actions Canary Deploys with Rollback" (starts from its final/)
- Observability

## Setup
1. As in the lecture "The Platform Stack and RAG over Docs with Workflow Triggers"; optional Docker for the OpenTelemetry Collector.

## Steps (same order as the video)
1. Add tracing and propagation.
2. Run the telemetry tests.
3. Read the Collector config and the SLOs.
4. Run the SLO report.
5. Run all tests.

## Expected output
```
availability_sli           0.99276
budget_used_today          1.45
page_alert_first_fired     14:20
$ pytest -q
16 passed
```

## Troubleshooting
- The worker span starts a new trace -> The traceparent field must be written into the stream message and extracted in the worker
- No spans exported -> Set OTEL_EXPORTER_OTLP_ENDPOINT (the exporter posts to <endpoint>/v1/traces)

## Try it yourself
- Add a span metric for first-token time and an SLO panel for it.
- Add a workflow-freshness SLI from the publish and process span times.

## What this lab covers
Trace an AI product end to end across a queue, define SLOs that match what customers feel, and alert on error-budget burn.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Tests and report
2. With a Collector

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Grafana Alerting with the page alert firing from 14:20 during a bad deploy on AWS: no Grafana stack or live AWS traffic in the exercise

See `CHANGES.md` for what was corrected compared with the first version of these files.
