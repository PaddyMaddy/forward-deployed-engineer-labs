"""Offline stand-ins for the three provider APIs (HTTP level), used by demo.py and the tests.

They speak each provider's real wire format, so the real SDKs and adapters run unchanged. The "model" is scripted:
turn 1 asks for tools, turn 2 answers from the tool results it was sent. Optional failures (503) test retries."""
from __future__ import annotations

import json

import httpx
import httpx2


def _answer_from(results: list[dict]) -> str:
    inc = next((r for r in results if "number" in r and "short_description" in r), None)
    kb = next((r for r in results if "articles" in r), None)
    parts = []
    if inc:
        parts.append(f"{inc['number']} ({inc['short_description']}) is priority {inc['priority']}, state {inc['state']}, with {inc['assignment_group']}.")
    if kb and kb["articles"]:
        a = kb["articles"][0]
        parts.append(f"Knowledge article {a['number']} '{a['title']}' should help: {a['text']}")
    return " ".join(parts) or "I could not find that incident."


CALLS = [("get_incident", {"number": "INC0010002"}), ("search_knowledge", {"query": "VPN"})]


def openai_transport(fail_first: int = 0, always_fail: bool = False):
    state = {"n": 0}

    def handler(req):
        state["n"] += 1
        if always_fail or state["n"] <= fail_first:
            return httpx2.Response(503, json={"error": {"message": "The server is overloaded", "type": "server_error"}})
        body = json.loads(req.content)
        outputs = [json.loads(i["output"]) for i in body["input"] if isinstance(i, dict) and i.get("type") == "function_call_output"]
        base = {"id": f"resp_{state['n']}", "object": "response", "created_at": 1, "model": body["model"], "status": "completed",
                "usage": {"input_tokens": 300, "output_tokens": 40, "total_tokens": 340, "input_tokens_details": {"cached_tokens": 0},
                          "output_tokens_details": {"reasoning_tokens": 0}}, "parallel_tool_calls": True, "tool_choice": "auto", "tools": []}
        if not outputs:
            out = [{"type": "function_call", "id": f"fc_{i}", "call_id": f"call_{i}", "name": n, "arguments": json.dumps(a), "status": "completed"}
                   for i, (n, a) in enumerate(CALLS)]
        else:
            out = [{"type": "message", "id": "msg_1", "role": "assistant", "status": "completed",
                    "content": [{"type": "output_text", "text": _answer_from(outputs), "annotations": []}]}]
        return httpx2.Response(200, json=base | {"output": out})
    return httpx2.MockTransport(handler), state


def anthropic_transport(fail_first: int = 0):
    state = {"n": 0}

    def handler(req):
        state["n"] += 1
        if state["n"] <= fail_first:
            return httpx2.Response(529, json={"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}})
        body = json.loads(req.content)
        results = [json.loads(b["content"]) for m in body["messages"] if m["role"] == "user" and isinstance(m["content"], list)
                   for b in m["content"] if b.get("type") == "tool_result"]
        base = {"id": f"msg_{state['n']}", "type": "message", "role": "assistant", "model": body["model"], "stop_sequence": None,
                "usage": {"input_tokens": 320, "output_tokens": 45}}
        if not results:
            content = [{"type": "tool_use", "id": f"toolu_{i}", "name": n, "input": a} for i, (n, a) in enumerate(CALLS)]
            return httpx2.Response(200, json=base | {"content": content, "stop_reason": "tool_use"})
        return httpx2.Response(200, json=base | {"content": [{"type": "text", "text": _answer_from(results)}], "stop_reason": "end_turn"})
    return httpx2.MockTransport(handler), state


def gemini_transport():
    state = {"n": 0}

    def handler(req):
        state["n"] += 1
        body = json.loads(req.content)
        results = [p["functionResponse"]["response"] for c in body["contents"] for p in c.get("parts", []) if "functionResponse" in p]
        if not results:
            parts = [{"functionCall": {"name": n, "args": a}} for n, a in CALLS]
        else:
            parts = [{"text": _answer_from(results)}]
        return httpx.Response(200, json={"candidates": [{"content": {"role": "model", "parts": parts}, "finishReason": "STOP"}],
                                         "usageMetadata": {"promptTokenCount": 280, "candidatesTokenCount": 30, "totalTokenCount": 310}})
    return httpx.MockTransport(handler), state
