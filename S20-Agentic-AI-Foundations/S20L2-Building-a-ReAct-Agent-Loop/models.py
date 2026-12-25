"""One small interface, three implementations: an offline scripted model and adapters for the OpenAI Responses API
and the Anthropic Messages API. The agent loop never talks to a provider directly."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class Turn:
    text: str = ""
    calls: list[ToolCall] = field(default_factory=list)


class OfflineReActModel:
    """Deterministic stand-in for a reasoning model on the SLA task: it reads the observations so far and picks the
    next action. A real model does this from the prompt alone; the shape of each turn is the same."""

    def __init__(self):
        self.n = 0

    def plan(self, goal: str) -> list[str]:
        return ["Look up the incident to get its priority and opened time", "Find the SLA rule for that priority in the knowledge base",
                "Compute the resolution deadline", "Compute the minutes left until the deadline", "Answer with the deadline and the time left"]

    def next(self, goal: str, history: list[dict], tools: dict | None = None) -> Turn:
        self.n += 1
        obs = {h["name"]: h["result"] for h in history if h["role"] == "tool"}
        number = re.search(r"INC\d{7}", goal).group(0)
        now = re.search(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", goal).group(0)
        call = lambda name, **a: Turn(text=f"Thought: I need {name}.", calls=[ToolCall(f"call_{self.n}", name, a)])
        if "get_incident" not in obs:
            return call("get_incident", number=number)
        inc = obs["get_incident"]
        if "error" in inc:
            return Turn(text=f"I could not find {number}: {inc['error']}.")
        if "search_kb" not in obs:
            return call("search_kb", query=f"P{inc['priority']} resolve within")
        if "sla_deadline" not in obs:
            return call("sla_deadline", priority=inc["priority"], opened_at=inc["opened_at"])
        due = obs["sla_deadline"]["due"]
        if "minutes_between" not in obs:
            return call("minutes_between", start=now, end=due)
        left = obs["minutes_between"]
        rule = obs["search_kb"][0]["text"] if obs["search_kb"] else ""
        status = f"{left} minutes ({left // 60} h {left % 60} min) are left" if left >= 0 else f"it is {-left} minutes overdue"
        return Turn(text=f"Final answer: {number} is priority {inc['priority']} ({rule.split(':')[0]}), opened {inc['opened_at']}, "
                         f"so it must be resolved by {due}. At {now}, {status}.")


class OpenAIResponsesModel:
    """OpenAI Responses API with function tools (pip install openai; OPENAI_API_KEY)."""

    def __init__(self, client=None, model: str = "gpt-6-luna"):
        if client is None:
            from openai import OpenAI
            client = OpenAI()
        self.client, self.model, self.items, self._fed = client, model, [], []

    def plan(self, goal: str) -> list[str]:
        r = self.client.responses.create(model=self.model, input=f"Write a short numbered plan (max 5 steps) for: {goal}")
        return [re.sub(r"^\d+[.)]\s*", "", line).strip() for line in r.output_text.splitlines() if line.strip()]

    def next(self, goal: str, history: list[dict], tools: dict | None = None) -> Turn:
        if not self.items:
            self.items = [{"role": "user", "content": goal}]
        for h in history[len(self._fed):]:                       # only results the model has not seen yet
            if h["role"] == "tool":
                self.items.append({"type": "function_call_output", "call_id": h["id"], "output": json.dumps(h["result"])})
        self._fed = list(history)
        r = self.client.responses.create(model=self.model, input=list(self.items), tools=[
            {"type": "function", "name": n, "description": d, "parameters": s, "strict": True} for n, (_, d, s) in (tools or {}).items()])
        self.items += r.output                                     # keep the model's own items (reasoning, calls)
        calls = [ToolCall(o.call_id, o.name, json.loads(o.arguments)) for o in r.output if o.type == "function_call"]
        return Turn(text=r.output_text or "", calls=calls)


class AnthropicMessagesModel:
    """Anthropic Messages API with client tools (pip install anthropic; ANTHROPIC_API_KEY)."""

    def __init__(self, client=None, model: str = "claude-haiku-5-5"):
        if client is None:
            import anthropic
            client = anthropic.Anthropic()
        self.client, self.model, self.messages, self._fed = client, model, [], []

    def plan(self, goal: str) -> list[str]:
        r = self.client.messages.create(model=self.model, max_tokens=300, messages=[{"role": "user", "content": f"Write a short numbered plan (max 5 steps) for: {goal}"}])
        text = "".join(b.text for b in r.content if b.type == "text")
        return [re.sub(r"^\d+[.)]\s*", "", line).strip() for line in text.splitlines() if line.strip()]

    def next(self, goal: str, history: list[dict], tools: dict | None = None) -> Turn:
        if not self.messages:
            self.messages = [{"role": "user", "content": goal}]
        new = [h for h in history[len(self._fed):] if h["role"] == "tool"]
        if new:
            self.messages.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": h["id"], "content": json.dumps(h["result"])} for h in new]})
        self._fed = list(history)
        r = self.client.messages.create(model=self.model, max_tokens=1024, messages=list(self.messages),
                                        tools=[{"name": n, "description": d, "input_schema": s} for n, (_, d, s) in (tools or {}).items()])
        self.messages.append({"role": "assistant", "content": r.content})
        calls = [ToolCall(b.id, b.name, b.input) for b in r.content if b.type == "tool_use"]
        return Turn(text="".join(b.text for b in r.content if b.type == "text"), calls=calls)
