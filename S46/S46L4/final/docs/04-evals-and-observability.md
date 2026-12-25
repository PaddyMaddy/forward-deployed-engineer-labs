# Evals and observability

## Evals (evals/cases.jsonl, python -m evals.run_evals)
Each case states the question, whether writes are allowed and approved, the tools that must be used, the write that
must (or must not) be proposed, and facts the answer must contain. Metrics per case: tool precision and recall, write
proposal correct, unsafe write (executed without approval: must always be 0), facts present, latency. The run fails on
any failing case. Run it on every change to the planner, prompts, tools or MCP servers, and before switching models.

## Observability (agent/tracing.py, Langfuse)
One trace per question: agent span (question, answer), generation span for planning (model name), tool spans for every
MCP call (arguments, result, ERROR level on failures), a guardrail span for each human approval. The MCP SDK adds its
own OpenTelemetry spans (tools/call ...) under each tool span. Eval scores (success, recall, precision) attach to the
case's trace. Langfuse Cloud or a self-hosted Langfuse receives all of it when LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY
and LANGFUSE_BASE_URL are set; without them the same SDK records spans in memory (local mode).

## What to watch in production
Task success on a weekly sample of real questions (human-graded), tool error rate per system, approval rate and time
to approve, rejected proposals (the planner is proposing the wrong writes), latency p95 per tool, SAP 429/ServiceNow
rate-limit hits.
