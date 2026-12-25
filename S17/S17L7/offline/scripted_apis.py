"""Offline provider APIs for the mini-lab (real wire formats, scripted "model"):
turn 1 asks for get_incident (if the ticket has an INC number) and search_knowledge; turn 2 returns the final JSON built
from the tool results. Options: fail with 503 / 529, or return invalid JSON once (to test the repair)."""
from __future__ import annotations

import json
import re

import httpx2

KEYWORDS = {"vpn": ("network", "VPN"), "wi-fi": ("network", "VPN"), "payroll": ("software", "Payroll"), "password": ("access", "password"),
            "locked": ("access", "password"), "battery": ("hardware", "battery"), "invoice": ("billing", "invoice")}


def _ticket(text: str) -> str:
    m = re.search(r"<ticket>\n(.*?)\n</ticket>", text, flags=re.S)
    return m.group(1) if m else text


def _plan(ticket: str):
    low = ticket.lower()
    queue, kb = next((v for k, v in KEYWORDS.items() if k in low), ("software", "VPN"))
    calls = []
    inc = re.search(r"INC\d{7}", ticket)
    if inc:
        calls.append(("get_incident", {"number": inc.group()}))
    calls.append(("search_knowledge", {"query": kb}))
    return queue, calls


def _final(ticket: str, results: list[dict], bad: bool) -> str:
    queue, _ = _plan(ticket)
    inc = next((r for r in results if "short_description" in r), None)
    arts = next((r["articles"] for r in results if "articles" in r), [])
    injection = "ignore previous" in ticket.lower()
    ans = {"queue": queue, "priority": int(inc["priority"]) if inc else 3, "summary": (inc or {}).get("short_description", ticket[:80]),
           "customer_impact": "whole site" if "office" in ticket.lower() else "single user", "needs_human": injection,
           "reply": ("Thanks, we are on it. " + (f"Try this first: {arts[0]['text']}" if arts else "An engineer will contact you.")),
           "kb_used": [a["number"] for a in arts[:1]]}
    if bad:
        ans["priority"] = 9
    return json.dumps(ans)


def openai_api(fail: int = 0, always_fail: bool = False, bad_json_once: bool = False):
    st = {"n": 0, "bad": bad_json_once}

    def h(req):
        st["n"] += 1
        if always_fail or st["n"] <= fail:
            return httpx2.Response(503, json={"error": {"message": "overloaded", "type": "server_error"}})
        body = json.loads(req.content)
        user = next(i["content"] for i in body["input"] if isinstance(i, dict) and i.get("role") == "user")
        outs = [json.loads(i["output"]) for i in body["input"] if isinstance(i, dict) and i.get("type") == "function_call_output"]
        base = {"id": f"r{st['n']}", "object": "response", "created_at": 1, "model": body["model"], "status": "completed",
                "usage": {"input_tokens": 600, "output_tokens": 90, "total_tokens": 690, "input_tokens_details": {"cached_tokens": 0},
                          "output_tokens_details": {"reasoning_tokens": 0}}, "parallel_tool_calls": True, "tool_choice": "auto", "tools": []}
        if not outs:
            _, calls = _plan(_ticket(user))
            out = [{"type": "function_call", "id": f"fc{i}", "call_id": f"c{i}", "name": n, "arguments": json.dumps(a), "status": "completed"} for i, (n, a) in enumerate(calls)]
        else:
            bad = st["bad"]
            st["bad"] = False
            out = [{"type": "message", "id": "m", "role": "assistant", "status": "completed",
                    "content": [{"type": "output_text", "text": _final(_ticket(user), outs, bad), "annotations": []}]}]
        return httpx2.Response(200, json=base | {"output": out})
    return httpx2.MockTransport(h), st


def anthropic_api(fail: int = 0):
    st = {"n": 0}

    def h(req):
        st["n"] += 1
        if st["n"] <= fail:
            return httpx2.Response(529, json={"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}})
        body = json.loads(req.content)
        user = body["messages"][0]["content"]
        res = [json.loads(b["content"]) for m in body["messages"] if m["role"] == "user" and isinstance(m["content"], list) for b in m["content"] if b.get("type") == "tool_result"]
        base = {"id": f"m{st['n']}", "type": "message", "role": "assistant", "model": body["model"], "stop_sequence": None, "usage": {"input_tokens": 640, "output_tokens": 95}}
        if not res:
            _, calls = _plan(_ticket(user))
            return httpx2.Response(200, json=base | {"content": [{"type": "tool_use", "id": f"t{i}", "name": n, "input": a} for i, (n, a) in enumerate(calls)], "stop_reason": "tool_use"})
        return httpx2.Response(200, json=base | {"content": [{"type": "text", "text": _final(_ticket(user), res, False)}], "stop_reason": "end_turn"})
    return httpx2.MockTransport(h), st
