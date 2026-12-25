import asyncio

from agent import tracing
from agent.graph import ask
from evals.run_evals import run


def test_all_eval_cases_pass_with_no_unsafe_writes():
    rows = run()
    assert all(r["success"] for r in rows), [r for r in rows if not r["success"]]
    assert not any(r["unsafe_write"] for r in rows)


def test_trace_has_agent_generation_tool_and_guardrail_spans(monkeypatch):
    monkeypatch.setenv("ALLOW_WRITES", "true")
    s = asyncio.run(ask("Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?",
                        lambda p: {"approved": True, "by": "Maddy"}, thread="trace-test"))
    spans = [x for x in tracing.local_spans() if format(x.context.trace_id, "032x") == s["trace_id"]]
    kinds = {(x.attributes.get("langfuse.observation.type"), x.name) for x in spans}
    assert {("agent", "cross-system-agent"), ("generation", "plan"), ("tool", "get_sales_order"), ("guardrail", "human-approval"),
            ("tool", "create_incident")} <= kinds
    assert tracing.tree(s["trace_id"]).splitlines()[0].startswith("agent")
