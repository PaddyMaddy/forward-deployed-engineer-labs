"""An offline Model for the OpenAI Agents SDK: it plays back a fixed sequence of tool calls and then builds the final
TriageReport from what the tools returned. It implements the SDK's Model interface, so Runner, function tools,
structured output validation and tracing hooks all run for real; only the "thinking" is scripted."""
from __future__ import annotations

import json
import re

from agents import Usage
from agents.items import ModelResponse
from agents.models.interface import Model
from openai.types.responses import ResponseFunctionToolCall, ResponseOutputMessage, ResponseOutputText


def outputs(items) -> list[dict]:
    """Tool results the Runner has fed back so far (function_call_output items), parsed."""
    if isinstance(items, str):
        return []
    res = []
    for it in items:
        if isinstance(it, dict) and it.get("type") == "function_call_output":
            out = it["output"]
            res.append(json.loads(out) if isinstance(out, str) and out[:1] in "{[" else {"text": out})
    return res


def triage_policy(user_text: str, seen: list[dict]):
    """What a good model does for the triage task, step by step."""
    number = re.search(r"INC\d{7}", user_text).group(0)
    if len(seen) == 0:
        return ("get_incident", {"number": number})
    customer = re.search(r"for (.+?) since", seen[0]["short_description"]).group(1)
    if len(seen) == 1:
        return ("query_orders", {"customer": customer, "status": "pending"})
    if len(seen) == 2:
        return ("read_contract", {"name": "acme-retail-sample-contract.md"})
    inc, orders, contract = seen[0], seen[1], seen[2]
    hours = int(re.search(rf"priority {inc['priority']} within (\d+) hours", contract["text"]).group(1))
    credit = float(re.search(r"credits (\d+)%", contract["text"]).group(1))
    return {"incident": number, "priority": inc["priority"], "customer": customer, "pending_orders": orders["count"],
            "value_at_risk_usd": orders["total_usd"], "resolve_within_hours": hours, "credit_per_late_hour_pct": credit,
            "recommendation": f"Resolve within {hours} h of opening; send status updates every 2 h; "
                              f"each late hour costs {credit:g}% of USD {orders['total_usd']:,}.",
            "sources": [f"ServiceNow {number}", f"orders.db ({orders['count']} pending orders)", f"contracts/{contract['name']}"]}


class ScriptedModel(Model):
    def __init__(self, policy=triage_policy):
        self.policy, self.calls = policy, 0

    async def get_response(self, system_instructions, input, model_settings, tools, output_schema, handoffs, tracing,
                           *, previous_response_id=None, conversation_id=None, prompt=None, **kwargs) -> ModelResponse:
        self.calls += 1
        user = input if isinstance(input, str) else next(i["content"] for i in input if isinstance(i, dict) and i.get("role") == "user")
        action = self.policy(user, outputs(input))
        if isinstance(action, tuple):
            name, args = action
            out = [ResponseFunctionToolCall(type="function_call", call_id=f"call_{self.calls}", name=name,
                                            arguments=json.dumps(args), id=f"fc_{self.calls}", status="completed")]
        else:
            out = [ResponseOutputMessage(type="message", id=f"msg_{self.calls}", role="assistant", status="completed",
                                         content=[ResponseOutputText(type="output_text", text=json.dumps(action), annotations=[])])]
        return ModelResponse(output=out, usage=Usage(requests=1, input_tokens=0, output_tokens=0, total_tokens=0), response_id=None)

    def stream_response(self, *args, **kwargs):
        raise NotImplementedError("streaming is not used in this exercise")
