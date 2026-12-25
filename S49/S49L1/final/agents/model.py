"""The model behind the agents is injectable.

RuleBasedModel: deterministic stand-in used in the lab and the tests (keyword rules), so every run is repeatable.
OpenAIModel:    production; same two calls, answered by an LLM with structured output (needs OPENAI_API_KEY).
"""
from __future__ import annotations

import json
import os
from typing import Protocol

import httpx

CATEGORIES = {"network": "Network Ops", "software": "App Support", "hardware": "Field Services", "inquiry": "Service Desk"}


class Model(Protocol):
    def route(self, done: list[str], options: list[str], facts: dict) -> str: ...   # next worker or "FINISH"
    def classify(self, text: str) -> dict: ...                                       # {"category", "assignment_group", "priority"}


class RuleBasedModel:
    RULES = [("network", ("vpn", "wifi", "network", "dns", "proxy")), ("hardware", ("laptop", "battery", "printer", "monitor")),
             ("software", ("job", "export", "payroll", "application", "error", "failed")), ("inquiry", ("password", "access", "how"))]

    def route(self, done: list[str], options: list[str], facts: dict) -> str:
        if facts.get("needs_change") and "change" in options and "change" not in done and "servicenow" in done:
            return "change"
        return next((w for w in options if w not in done and w != "change"), "FINISH")

    def classify(self, text: str) -> dict:
        t = text.lower()
        cat = next((c for c, words in self.RULES if any(w in t for w in words)), "inquiry")
        prio = "1" if "battery" in t or "outage" in t else "2" if cat in ("network", "software") else "3"
        return {"category": cat, "assignment_group": CATEGORIES[cat], "priority": prio}



class OpenAIModel:
    def __init__(self, model: str | None = None):
        self.model = model or os.getenv("LLM_MODEL", "gpt-5-mini")

    def _json(self, system: str, user: str, schema: dict) -> dict:
        r = httpx.post("https://api.openai.com/v1/chat/completions", timeout=60,
                       headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                       json={"model": self.model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                             "response_format": {"type": "json_schema", "json_schema": {"name": "out", "strict": True, "schema": schema}}})
        r.raise_for_status()
        return json.loads(r.json()["choices"][0]["message"]["content"])

    def route(self, done: list[str], options: list[str], facts: dict) -> str:
        schema = {"type": "object", "additionalProperties": False, "required": ["next"], "properties": {"next": {"enum": [*options, "FINISH"]}}}
        return self._json("You supervise an IT-ops team. Pick the next worker, or FINISH when the incident is handled. "
                          "Order: triage, runbook, servicenow; 'change' only if the runbook needs a change request.",
                          json.dumps({"done": done, "facts": facts}), schema)["next"]

    def classify(self, text: str) -> dict:
        schema = {"type": "object", "additionalProperties": False, "required": ["category", "assignment_group", "priority"],
                  "properties": {"category": {"enum": list(CATEGORIES)}, "assignment_group": {"enum": list(CATEGORIES.values())},
                                 "priority": {"enum": ["1", "2", "3", "4"]}}}
        return self._json("Classify the IT incident.", text, schema)
