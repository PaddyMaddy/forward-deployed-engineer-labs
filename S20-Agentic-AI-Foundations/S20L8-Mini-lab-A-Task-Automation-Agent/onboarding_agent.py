"""A task-automation agent (LangChain 1.x create_agent on LangGraph) that picks its own tools to finish an onboarding job:
a todo list for planning, a human approval before any email, a cap on tool calls, and a checker that proves the job is done."""
from __future__ import annotations

import json
import re

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, TodoListMiddleware, ToolCallLimitMiddleware
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver

from fake_llm import get_chat_model, tool_call
from onboarding_tools import TOOLS, username_for

SYSTEM = ("You are PaddyMaddy's onboarding agent. For each request: read the role profile, plan with write_todos, then create "
          "the account, set groups, order a laptop only if the profile has one, grant VPN for the profile's days, book a "
          "first-day meeting with the manager and send a welcome email. Use only the tools; never invent values.")
STEPS = ["Read the role profile", "Create the account", "Add access groups", "Order a laptop (if the role has one)",
         "Grant VPN", "Book the first-day meeting", "Send the welcome email"]


def offline_rules(messages, tools):
    """Offline stand-in for the model: looks at which tools already ran and picks the next one from the profile."""
    req = next(m.content for m in messages if isinstance(m, HumanMessage))
    name, role, date, manager = re.search(r"Onboard (.+?) as (.+?) starting (\S+), manager (\w+)", req).groups()
    done = {m.name: m.content for m in messages if isinstance(m, ToolMessage)}
    user = username_for(name)
    if "get_role_profile" not in done:
        return AIMessage("", tool_calls=[tool_call("get_role_profile", role=role)])
    prof = json.loads(done["get_role_profile"])
    if "write_todos" not in done:
        return AIMessage("", tool_calls=[tool_call("write_todos", todos=[{"content": s, "status": "pending"} for s in STEPS])])
    plan = [("create_account", dict(full_name=name, role=role, start_date=date)),
            ("add_to_groups", dict(user_name=user, groups=prof["groups"])),
            ("order_laptop", dict(user_name=user, model=prof["laptop"])) if prof["laptop"] else None,
            ("grant_vpn", dict(user_name=user, days=prof["vpn_days"])),
            ("schedule_meeting", dict(title=f"Welcome {name.split(' (')[0]}", attendees=[user, manager], date=date)),
            ("send_email", dict(to=f"{user}@paddymaddy.com", subject="Welcome to PaddyMaddy",
                                body=f"Hi {name.split(' (')[0]}, welcome! Your first-day meeting with {manager} is on {date}."))]
    for step in plan:
        if step and step[0] not in done:
            return AIMessage("", tool_calls=[tool_call(step[0], **step[1])])
    held = done["send_email"].startswith("User rejected")
    if sum(1 for m in messages if isinstance(m, ToolMessage) and m.name == "write_todos") < 2:
        return AIMessage("", tool_calls=[tool_call("write_todos", todos=[{"content": s, "status": "pending" if held and s.startswith("Send")
                                                                          else "completed"} for s in STEPS])])
    if held:
        return f"Onboarding of {name} ({user}) is NOT complete: the welcome email was held by the reviewer " \
               f"({done['send_email'].split('reason: ')[-1]}). Everything else is done."
    return f"Onboarding of {name} ({user}) is complete: account, groups {prof['groups']}, " \
           f"{'laptop ' + prof['laptop'] if prof['laptop'] else 'no laptop'}, VPN {prof['vpn_days']} days, meeting with {manager} on {date}, welcome email sent."


def build_agent(model=None):
    return create_agent(model or get_chat_model(offline_rules), TOOLS, system_prompt=SYSTEM,
                        middleware=[TodoListMiddleware(),
                                    HumanInTheLoopMiddleware(interrupt_on={"send_email": True}),
                                    ToolCallLimitMiddleware(run_limit=15)],
                        checkpointer=InMemorySaver())
