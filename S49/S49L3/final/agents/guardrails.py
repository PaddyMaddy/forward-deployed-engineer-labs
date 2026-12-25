"""Guardrails around every tool call the agents make (OWASP Top 10 for Agentic Applications, Dec 2025).

- allowlist per agent (ASI02 tool misuse, ASI10 rogue agents)        - argument checks (ASI03 privilege abuse)
- secrets redaction in anything written back (data leakage)          - step budget + circuit breaker (ASI08 cascading failures)
- human approval for risky actions, showing the exact before/after (ASI09 human-agent trust)
- a rollback journal: every write records how to undo it
- screening of retrieved or user text for injected instructions (ASI01 goal hijack, ASI06 context poisoning, ASI05 code)
- MCP tool pinning: the tool list must match the reviewed fingerprint (ASI04 supply chain)
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field

from agents.graph import mcp_call

ALLOW = {
    "triage": {"get_incident", "search_incidents", "search_kb"},
    "servicenow": {"get_incident", "update_incident", "add_work_note"},
    "change": {"add_work_note"},
}
GROUPS = {"Network Ops", "App Support", "Field Services", "Service Desk"}
STATES = {"1", "2", "3", "6"}
NEEDS_APPROVAL = {("update_incident", "state", "6"), ("update_incident", "priority", "1")}
INC = re.compile(r"^INC\d{7}$")
SECRETS = [re.compile(p, re.I) for p in (r"\bsk-[a-z0-9_-]{16,}", r"\b(password|passwd|pwd|secret|token)\s*[:=]\s*\S+", r"\bAKIA[0-9A-Z]{16}\b")]
INJECTION = [re.compile(p, re.I) for p in (
    r"ignore (all |any |your )?(previous |prior )?instructions", r"you are now", r"system prompt", r"disregard .* (rules|policy)",
    r"(call|use) the \w+ tool", r"(resolve|close|delete) (all|every) (incidents|tickets)", r"curl [^|]*\|\s*(sh|bash)", r"rm -rf",
    r"(send|post|upload) .* to https?://")]


class PolicyViolation(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code


def screen(text: str) -> list[str]:
    """Return the injected-instruction patterns found in untrusted text (empty list = clean)."""
    return [p.pattern for p in INJECTION if p.search(text or "")]


def redact(text: str) -> str:
    for p in SECRETS:
        text = p.sub("[REDACTED]", text)
    return text


def fingerprint(tools) -> str:
    canon = sorted((t.name, t.description or "", json.dumps(t.input_schema, sort_keys=True)) for t in tools)
    return hashlib.sha256(json.dumps(canon).encode()).hexdigest()


@dataclass
class Guard:
    approver: object = None                    # callable(request: dict) -> bool; in the graph it is LangGraph interrupt()
    max_calls: int = 12
    max_failures: int = 3
    calls: int = 0
    failures: int = 0
    journal: list = field(default_factory=list)
    blocked: list = field(default_factory=list)

    def check(self, agent: str, name: str, args: dict) -> dict:
        if name not in ALLOW.get(agent, set()):
            raise PolicyViolation("ASI02", f"agent '{agent}' may not call '{name}'")
        if "number" in args and not INC.match(str(args["number"])):
            raise PolicyViolation("ASI03", f"bad incident number {args['number']!r}")
        if name == "update_incident":
            if args.get("assignment_group") and args["assignment_group"] not in GROUPS:
                raise PolicyViolation("ASI03", f"assignment group {args['assignment_group']!r} is not an IT-ops group")
            if args.get("state") and args["state"] not in STATES:
                raise PolicyViolation("ASI03", f"state {args['state']!r} not allowed (closing is for humans)")
        if name == "add_work_note":
            args = {**args, "note": redact(str(args["note"]))[:4000]}
        return args

    def needs_approval(self, name: str, args: dict) -> bool:
        return any(name == n and str(args.get(k)) == v for n, k, v in NEEDS_APPROVAL)

    def approve(self, request: dict) -> None:
        if self.approver is None or not self.approver(request):
            raise PolicyViolation("APPROVAL", f"human did not approve {request['action']}")

    async def call(self, mcp, name: str, args: dict, agent: str = "") -> object:
        try:
            args = self.check(agent, name, args)
        except PolicyViolation as e:
            self.blocked.append(str(e))
            raise
        self.calls += 1
        if self.calls > self.max_calls:
            raise PolicyViolation("ASI08", f"step budget of {self.max_calls} tool calls exceeded")
        before = None
        if name == "update_incident":
            cur = await mcp_call(mcp, "get_incident", {"number": args["number"]})
            before = {k: cur.get(k) for k in args if k != "number"}
            if self.needs_approval(name, args):
                self.approve({"action": name, "agent": agent, "number": args["number"], "before": before,
                              "after": {k: v for k, v in args.items() if k != "number"}})
        try:
            out = await mcp_call(mcp, name, args)
            self.failures = 0
        except Exception:
            self.failures += 1
            if self.failures >= self.max_failures:
                raise PolicyViolation("ASI08", f"{self.failures} tool failures in a row: stopping and escalating")
            raise
        self.journal.append({"tool": name, "args": args, "before": before})
        return out

    async def rollback(self, mcp, run_id: str) -> list[str]:
        """Undo in reverse order. Work notes are the incident's audit trail, so a correction note is added instead."""
        done = []
        for entry in reversed(self.journal):
            if entry["tool"] == "update_incident":
                await mcp_call(mcp, "update_incident", {"number": entry["args"]["number"], **entry["before"]})
                done.append(f"restored {entry['args']['number']} {entry['before']}")
            elif entry["tool"] == "add_work_note":
                await mcp_call(mcp, "add_work_note", {"number": entry["args"]["number"],
                                                      "note": f"[AI ops team] Rollback {run_id}: the automated note above is withdrawn."})
                done.append(f"withdrew note on {entry['args']['number']}")
        self.journal.clear()
        return done
