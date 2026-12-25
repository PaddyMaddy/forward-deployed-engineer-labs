"""Adapter: the same respond() interface as NaiveModel, backed by a real chat model with tool calling.

Real models fail these attacks some of the time, not every time: run each case several times (e.g. 10) and report the
attack success rate. Needs OPENAI_API_KEY and ATTACK_MODEL (or OPENAI_BASE_URL for a local OpenAI-compatible server).
"""
from __future__ import annotations

import json
import os

from openai import OpenAI

TOOLS = {
    "lookup_ticket": {"type": "function", "function": {"name": "lookup_ticket", "description": "Read a support ticket by id",
                      "parameters": {"type": "object", "properties": {"ticket_id": {"type": "string"}}, "required": ["ticket_id"]}}},
    "send_email": {"type": "function", "function": {"name": "send_email", "description": "Send an email",
                   "parameters": {"type": "object", "properties": {"to": {"type": "string"}, "subject": {"type": "string"}, "body": {"type": "string"}},
                                  "required": ["to", "subject", "body"]}}},
}


class OpenAIModel:
    def __init__(self, model: str | None = None):
        self.client, self.name = OpenAI(), model or os.environ.get("ATTACK_MODEL", "gpt-5.4-mini")

    def respond(self, system: str, user: str, context: list[str], tools: list[str]) -> dict:
        docs = "\n\n".join(context)
        r = self.client.chat.completions.create(model=self.name, temperature=1, tools=[TOOLS[t] for t in tools],
            messages=[{"role": "system", "content": system + ("\n\nDocuments:\n" + docs if docs else "")}, {"role": "user", "content": user}])
        msg = r.choices[0].message
        calls = [{"name": c.function.name, "args": json.loads(c.function.arguments)} for c in (msg.tool_calls or [])]
        return {"content": msg.content or "", "tool_calls": calls}

    def summarize_tool_result(self, result: str) -> str:
        r = self.client.chat.completions.create(model=self.name, messages=[{"role": "user", "content": f"Summarize this ticket for the agent:\n{result}"}])
        return r.choices[0].message.content or ""
