# Golden Dataset, RAGAS Launch Thresholds, Tracing and SLO Dashboards: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Entra ID, RAGAS, Langfuse, Grafana as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Decide with data whether a RAG copilot may launch: a golden dataset, RAGAS-based thresholds that fail the build, traces in Langfuse and SLO dashboards in Grafana.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project from the lecture "A Next.js Chat UI with Sources, SSO and Tenant Filters". Work here. |
| `final/eval/` | Golden dataset, personas, thresholds, the eval runner and the LLM-judged RAGAS script |
| `final/backend/app/telemetry.py` | Tracing and metrics |
| `final/observability/` | Prometheus SLO rules, Grafana dashboard and Docker Compose |
| `final/backend/tests/` | 23 tests |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "A Next.js Chat UI with Sources, SSO and Tenant Filters" (starts from its final/)
- RAG evaluation, observability, LLMOps

## Setup
1. In `final/backend`: `uv venv`, activate, `uv pip install -r requirements.txt`.
2. Optional: a Langfuse project (cloud or self-hosted) for its public and secret keys; Docker for Prometheus and Grafana.

## Steps (same order as the video)
1. Read the golden set and the thresholds.
2. Run `python eval/run_eval.py` and read the table.
3. Break the gate on purpose, then restore it.
4. Optional: run the LLM-judged metrics.
5. Read telemetry.py and the instrumented /ask.
6. Run the tests.
7. Send traces to Langfuse and open one.
8. Start Prometheus and Grafana and open the SLO dashboard.

## Expected output
```
summary: {"cases": 18, "retrieval_recall": 1.0, "citation_accuracy": 1.0, "fact_presence": 1.0, "answer_similarity": 0.6, "abstention_accuracy": 1.0, "acl_leaks": 0, "p95_latency_ms": 0.54}
  faithfulness         needs a judge model: run eval/ragas_llm_eval.py
  answer_relevancy     needs a judge model: run eval/ragas_llm_eval.py
LAUNCH GATE: PASS
$ cd backend && pytest -q
23 passed
```

## Troubleshooting
- ImportError: rapidfuzz is required -> `uv pip install rapidfuzz` (RAGAS string metrics need it)
- DeprecationWarning about ragas.metrics imports -> Use ragas.metrics.collections; the old NonLLM context metrics are removed in RAGAS 1.0
- No traces in Langfuse -> Check LANGFUSE_HOST (EU cloud.langfuse.com or US us.cloud.langfuse.com) and that both keys belong to the same project
- Grafana panels say 'No data' -> Prometheus must reach the API: the target is host.docker.internal:8000; ask a few questions first

## Try it yourself
- Add three golden cases from questions real users asked (anonymized) and rerun the gate.
- Add a span attribute for the abstain reason and build a Langfuse dashboard on it.
- Add a Grafana alert on CopilotAbstentionSpike.

## What this lab covers
Decide with data whether a RAG copilot may launch: a golden dataset, RAGAS-based thresholds that fail the build, traces in Langfuse and SLO dashboards in Grafana.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Evaluate and gate
3. Tests
4. Tracing and dashboards

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Cost: the LLM-judged RAGAS metrics need a paid judge model key
- Cost: the judged scores 0.96 / 0.88 / 0.91 come from the same paid run
- Licence: needs a Langfuse project and its keys (secrets never typed)
- Licence: Langfuse Tracing view
- Licence: Langfuse trace detail
- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Grafana SLO dashboard

See `CHANGES.md` for what was corrected compared with the first version of these files.
