"""A ReAct agent loop with an explicit plan, written from scratch: plan -> (think, act, observe) x N -> answer.
python agent_loop.py                 offline model (no key)
python agent_loop.py --provider openai | anthropic   (needs the provider SDK and API key)"""
from __future__ import annotations

import json
import sys

from models import AnthropicMessagesModel, OfflineReActModel, OpenAIResponsesModel
from tools import TOOLS, run_tool

MAX_STEPS = 8


def run(goal: str, model, max_steps: int = MAX_STEPS, verbose: bool = True) -> dict:
    plan = model.plan(goal)
    if verbose:
        print("PLAN")
        for i, step in enumerate(plan, 1):
            print(f"  {i}. {step}")
    history: list[dict] = []
    for step in range(1, max_steps + 1):
        turn = model.next(goal, history, TOOLS)
        if not turn.calls:                                     # no tool call = the model is done
            if verbose:
                print(f"\nSTEP {step}: {turn.text}")
            return {"answer": turn.text, "steps": step, "history": history, "plan": plan}
        for call in turn.calls:
            result = run_tool(call.name, call.args)
            history.append({"role": "tool", "id": call.id, "name": call.name, "args": call.args, "result": result})
            if verbose:
                print(f"\nSTEP {step}: {turn.text}\n  Action: {call.name}({json.dumps(call.args)})\n  Observation: {json.dumps(result)[:160]}")
    return {"answer": "Stopped: step limit reached without an answer.", "steps": max_steps, "history": history, "plan": plan}


if __name__ == "__main__":
    provider = sys.argv[sys.argv.index("--provider") + 1] if "--provider" in sys.argv else "offline"
    model = {"offline": OfflineReActModel, "openai": OpenAIResponsesModel, "anthropic": AnthropicMessagesModel}[provider]()
    goal = "Incident INC0010002: by when must it be resolved under our SLA, and how much time is left? It is now 2026-11-30 14:30."
    print("GOAL:", goal)
    out = run(goal, model)
    print(f"\nDone in {out['steps']} model turns, {len(out['history'])} tool calls.")
