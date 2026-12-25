"""The same onboarding job with the OpenAI Agents SDK: the LangChain tools' functions become function tools, send_email
needs approval (needs_approval=True), and the run pauses with interruptions until a person approves.
Needs OPENAI_API_KEY (model from OPENAI_AGENTS_MODEL, default gpt-6-luna)."""
import os
import sys

from agents import Agent, Runner, function_tool

import onboarding_tools as ot
from onboarding_agent import SYSTEM

TOOLS = [function_tool(t.func, name_override=t.name, description_override=t.description, needs_approval=(t.name == "send_email"))
         for t in ot.TOOLS]
agent = Agent(name="Onboarding", instructions=SYSTEM, tools=TOOLS, model=os.getenv("OPENAI_AGENTS_MODEL", "gpt-6-luna"))


def run(request: str):
    result = Runner.run_sync(agent, request, max_turns=15)
    while result.interruptions:                                  # paused before send_email
        state = result.to_state()
        for item in result.interruptions:
            print(f"Approve {item.name} {item.arguments}? [y/N] ", end="")
            (state.approve if input().strip().lower() == "y" else state.reject)(item)
        result = Runner.run_sync(agent, state)
    print(result.final_output)


if __name__ == "__main__":
    ot.reset()
    run(sys.argv[1] if len(sys.argv) > 1 else "Onboard Jordan Lee (sample) as finance analyst starting 12/07/2026, manager Maddy.")
    print("verify:", ot.verify("Onboard Jordan Lee (sample) as finance analyst starting 12/07/2026, manager Maddy.") or "DONE")
