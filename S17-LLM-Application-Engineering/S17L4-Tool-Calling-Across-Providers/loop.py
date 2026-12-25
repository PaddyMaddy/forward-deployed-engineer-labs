"""The agent loop: ask, run the requested tools, send results back, stop at a final answer or the step limit."""
from __future__ import annotations

import logging

from tools import Toolbox

log = logging.getLogger("toolloop")
SYSTEM = ("You are the PaddyMaddy service-desk assistant. Use the tools to look up facts; never invent incident data. "
          "Add a work note only when the user asks for it. Answer in at most 3 sentences.")


def run(adapter, toolbox: Toolbox, question: str, max_steps: int = 5) -> dict:
    adapter.start(SYSTEM, question)
    trace = []
    for step in range(1, max_steps + 1):
        turn = adapter.send()
        if not turn.calls:
            return {"answer": turn.text, "steps": step, "trace": trace, "provider": adapter.name}
        results = []
        for call in turn.calls:
            res, is_error = toolbox.run(call.name, call.args)
            log.info("tool %s(%s) -> %s", call.name, call.args, "error" if is_error else "ok")
            trace.append({"tool": call.name, "args": call.args, "error": is_error})
            results.append((call, res, is_error))
        adapter.add_results(results)
    return {"answer": "Stopped: too many tool steps; handing over to a person.", "steps": max_steps, "trace": trace, "provider": adapter.name}
