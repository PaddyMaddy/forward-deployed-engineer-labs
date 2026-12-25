"""The 'change' worker: an A2A hand-off from the LangGraph team to the change agent (another framework, another process)."""
from __future__ import annotations

from agents.a2a_client import ask_agent
from agents.graph import CI_HINTS, mcp_call


def make_change_node(mcp, agent_url: str, http=None, call=mcp_call):
    async def change(state) -> dict:
        inc, rb = state["incident"], state["runbook"]
        ci = next((v for k, v in CI_HINTS.items() if k in inc["short_description"].lower()), "unknown-ci")
        text = (f"Change needed for {inc['number']} ({inc['short_description']}). CI: {ci}. "
                f"Remediation: {' '.join(rb['remediation'].split())} Risk: low.")
        out = await ask_agent(agent_url, text, http)
        await call(mcp, "add_work_note", {"number": inc["number"], "note": f"[A2A {out['agent']}] {out['reply']}"})
        return {"change": out, "done": ["change"], "trace": [f"change (A2A -> {out['agent']}): {out['state']}: {out['reply']}"]}
    return change
