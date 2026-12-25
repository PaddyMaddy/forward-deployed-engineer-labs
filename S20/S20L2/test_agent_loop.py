import json
from types import SimpleNamespace as NS

import pytest

from agent_loop import run
from models import AnthropicMessagesModel, OfflineReActModel, OpenAIResponsesModel
from tools import TOOLS, calculator, run_tool

GOAL = "Incident INC0010002: by when must it be resolved under our SLA, and how much time is left? It is now 2026-11-30 14:30."


def test_offline_agent_finishes_the_job():
    out = run(GOAL, OfflineReActModel(), verbose=False)
    assert [h["name"] for h in out["history"]] == ["get_incident", "search_kb", "sla_deadline", "minutes_between"]
    assert "resolved by 2026-11-30 17:10" in out["answer"] and "160 minutes" in out["answer"]


def test_overdue_and_unknown_incident():
    assert "overdue" in run(GOAL.replace("14:30", "18:00"), OfflineReActModel(), verbose=False)["answer"]
    out = run(GOAL.replace("INC0010002", "INC0099999"), OfflineReActModel(), verbose=False)
    assert out["answer"].startswith("I could not find INC0099999") and out["steps"] == 2


def test_step_limit_stops_a_looping_model():
    class Looper:
        def plan(self, goal): return ["loop"]
        def next(self, goal, history, tools=None):
            from models import ToolCall, Turn
            return Turn("again", [ToolCall("c", "search_kb", {"query": "vpn"})])
    out = run(GOAL, Looper(), max_steps=3, verbose=False)
    assert out["answer"].startswith("Stopped") and len(out["history"]) == 3


def test_calculator_refuses_code():
    assert calculator("330 / 60") == 5.5
    with pytest.raises(ValueError):
        calculator("__import__('os').system('echo hi')")
    assert "error" in run_tool("calculator", {"expression": "2**100"})


def test_every_tool_schema_is_strict():
    for name, (_, desc, schema) in TOOLS.items():
        assert schema["additionalProperties"] is False and set(schema["required"]) == set(schema["properties"])


def test_openai_adapter_speaks_the_responses_format():
    sent = []
    def create(**kw):
        sent.append(kw)
        if len(sent) == 1:
            return NS(output=[NS(type="function_call", call_id="call_a", name="get_incident", arguments='{"number": "INC0010002"}')], output_text="")
        return NS(output=[NS(type="message")], output_text="done")
    m = OpenAIResponsesModel(client=NS(responses=NS(create=create)))
    t = m.next(GOAL, [], TOOLS)
    assert t.calls[0].name == "get_incident" and sent[0]["tools"][0]["type"] == "function" and sent[0]["tools"][0]["strict"]
    m.next(GOAL, [{"role": "tool", "id": "call_a", "name": "get_incident", "args": {}, "result": {"priority": "2"}}], TOOLS)
    assert sent[1]["input"][-1] == {"type": "function_call_output", "call_id": "call_a", "output": json.dumps({"priority": "2"})}


def test_anthropic_adapter_speaks_the_messages_format():
    sent = []
    def create(**kw):
        sent.append(json.loads(json.dumps(kw, default=lambda o: o.__dict__)))
        return NS(content=[NS(type="tool_use", id="toolu_1", name="get_incident", input={"number": "INC0010002"})], stop_reason="tool_use")
    m = AnthropicMessagesModel(client=NS(messages=NS(create=create)))
    assert m.next(GOAL, [], TOOLS).calls[0].id == "toolu_1" and "input_schema" in sent[0]["tools"][0]
    m.next(GOAL, [{"role": "tool", "id": "toolu_1", "name": "get_incident", "args": {}, "result": {"priority": "2"}}], TOOLS)
    assert sent[1]["messages"][-1]["content"][0] == {"type": "tool_result", "tool_use_id": "toolu_1", "content": json.dumps({"priority": "2"})}
