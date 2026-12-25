"""The same request with ONE agent that holds all three tools: fewer LLM calls, less latency, one prompt to maintain.
Use a supervisor only when specialists need different prompts, models, data or permissions."""
import json
import re
import sys

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from fake_llm import get_chat_model, tool_call
from specialists import budget_left, leave_balance, update_shipping_address


def rules(messages, tools):
    req = next(m.content for m in messages if isinstance(m, HumanMessage))
    results = {m.name: m.content for m in messages if isinstance(m, ToolMessage)}
    if not results:                                    # one turn, parallel tool calls
        calls = []
        office = re.search(r"to the (\w+) office", req)
        if office:
            calls.append(tool_call("update_shipping_address", user="paddy", office=office.group(1) + " office"))
        if re.search(r"leave|carry", req, re.I):
            calls.append(tool_call("leave_balance", user="paddy"))
        return AIMessage("", tool_calls=calls)
    lb = json.loads(results["leave_balance"]) if "leave_balance" in results else None
    parts = [f"Done: {results['update_shipping_address']}."] if "update_shipping_address" in results else []
    if lb:
        parts.append(f"Paddy has {lb['unused_days']} unused days; up to {lb['carry_over_max']} carry over, so {min(lb['unused_days'], lb['carry_over_max'])} days move to next year.")
    return " ".join(parts)


agent = create_agent(get_chat_model(rules), [update_shipping_address, leave_balance, budget_left],
                     system_prompt="You handle IT, HR and finance requests for PaddyMaddy staff.")

if __name__ == "__main__":
    req = sys.argv[1] if len(sys.argv) > 1 else ("Paddy is moving to the Denver office next week: update the shipping address for his laptop, "
                                                 "and how many leave days can he carry over?")
    out = agent.invoke({"messages": [{"role": "user", "content": req}]})
    print("ANSWER:", out["messages"][-1].content)
    print("LLM calls:", sum(1 for m in out["messages"] if m.type == "ai"))
