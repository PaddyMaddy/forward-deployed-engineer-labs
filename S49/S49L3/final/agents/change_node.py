"""The 'change' worker with guardrails: a human approves the A2A hand-off (seeing the exact request), and the remote
agent's reply is checked before anything is written back (ASI07 insecure inter-agent communication)."""
from __future__ import annotations

import re

from langgraph.types import interrupt

from agents.a2a_client import ask_agent
from agents.graph import CI_HINTS, mcp_call

REPLY = re.compile(r"^Created CHG\d{7} for [\w-]+: New \(awaiting approval\), window [^,]+, risk (low|moderate|high)\.$")


def make_change_node(mcp, agent_url: str, http=None, call=None, ask=ask_agent):
    async def change(state) -> dict:
        inc, rb = state["incident"], state["runbook"]
        ci = next((v for k, v in CI_HINTS.items() if k in inc["short_description"].lower()), "unknown-ci")
        text = (f"Change needed for {inc['number']} ({inc['short_description']}). CI: {ci}. "
                f"Remediation: {' '.join(rb['remediation'].split())} Risk: low.")
        decision = interrupt({"action": "a2a_handoff", "agent_url": agent_url, "request": text})
        if not decision:
            return {"done": ["change"], "trace": ["change: human declined the hand-off"]}
        out = await ask(agent_url, text, http)
        if not REPLY.match(out["reply"]):
            note = "[AI ops team] Change agent reply did not match the expected format; ignored. Raise the change manually."
            await (call or (lambda m, n, a, agent="": mcp_call(m, n, a)))(mcp, "add_work_note", {"number": inc["number"], "note": note}, agent="change")
            return {"change": {**out, "rejected": True}, "done": ["change"], "trace": [f"change: reply rejected ({out['reply'][:60]!r})"]}
        await (call or (lambda m, n, a, agent="": mcp_call(m, n, a)))(mcp, "add_work_note", {"number": inc["number"], "note": f"[A2A {out['agent']}] {out['reply']}"}, agent="change")
        return {"change": out, "done": ["change"], "trace": [f"change (A2A -> {out['agent']}): {out['state']}: {out['reply']}"]}
    return change
