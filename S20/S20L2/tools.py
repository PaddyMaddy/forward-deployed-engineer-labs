"""The agent's tools: plain Python functions plus a JSON schema each, so any provider can call them."""
from __future__ import annotations

import ast
import json
import operator
import re
from datetime import datetime, timedelta
from pathlib import Path

DATA = Path(__file__).parent / "data"
SLA_HOURS = {"1": 4, "2": 8, "3": 72, "4": 240}      # resolve targets from data/kb/incident-sla.md (P3/P4 simplified to clock hours)


def get_incident(number: str) -> dict:
    incidents = json.loads((DATA / "incidents.json").read_text())
    if number not in incidents:
        return {"error": f"no incident {number}"}
    return {"number": number, **incidents[number]}


def search_kb(query: str) -> list[dict]:
    words = {w for w in re.findall(r"[a-z0-9]+", query.lower()) if len(w) > 1}
    hits = []
    for p in sorted((DATA / "kb").glob("*.md")):
        for line in p.read_text().splitlines():
            score = len(words & set(re.findall(r"[a-z0-9]+", line.lower())))
            if score and not line.startswith(("#", "---", "id:", "title:", "owner:", "updated:", "access:", "department:")):
                hits.append({"source": p.name, "text": line.strip(), "score": score})
    return sorted(hits, key=lambda h: -h["score"])[:3]


def sla_deadline(priority: str, opened_at: str) -> dict:
    opened = datetime.strptime(opened_at, "%Y-%m-%d %H:%M")
    due = opened + timedelta(hours=SLA_HOURS[priority])
    return {"priority": priority, "resolve_within_hours": SLA_HOURS[priority], "due": due.strftime("%Y-%m-%d %H:%M")}


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.USub: operator.neg}


def calculator(expression: str) -> float:
    """Safe arithmetic: parses the expression and allows only numbers and + - * / (never eval())."""
    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        raise ValueError(f"not allowed: {ast.dump(node)[:40]}")
    return ev(ast.parse(expression, mode="eval").body)


def minutes_between(start: str, end: str) -> int:
    fmt = "%Y-%m-%d %H:%M"
    return int((datetime.strptime(end, fmt) - datetime.strptime(start, fmt)).total_seconds() // 60)


def _schema(props: dict, required: list[str]) -> dict:
    return {"type": "object", "properties": props, "required": required, "additionalProperties": False}


TOOLS = {
    "get_incident": (get_incident, "Get an incident by number, e.g. INC0010002.", _schema({"number": {"type": "string"}}, ["number"])),
    "search_kb": (search_kb, "Search the IT knowledge base; returns the 3 best lines.", _schema({"query": {"type": "string"}}, ["query"])),
    "sla_deadline": (sla_deadline, "Resolution deadline for a priority (1-4) and an opened_at time 'YYYY-MM-DD HH:MM'.",
                     _schema({"priority": {"type": "string", "enum": ["1", "2", "3", "4"]}, "opened_at": {"type": "string"}}, ["priority", "opened_at"])),
    "minutes_between": (minutes_between, "Minutes from start to end, both 'YYYY-MM-DD HH:MM'.",
                        _schema({"start": {"type": "string"}, "end": {"type": "string"}}, ["start", "end"])),
    "calculator": (calculator, "Evaluate + - * / arithmetic, e.g. '330 / 60'.", _schema({"expression": {"type": "string"}}, ["expression"])),
}


def run_tool(name: str, args: dict):
    if name not in TOOLS:
        return {"error": f"unknown tool {name}"}
    try:
        return TOOLS[name][0](**args)
    except Exception as e:                       # the model sees the error and can correct itself
        return {"error": f"{type(e).__name__}: {e}"}
