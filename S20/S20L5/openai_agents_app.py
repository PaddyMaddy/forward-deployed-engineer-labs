"""The three tools as OpenAI Agents SDK function tools, an agent with a typed output (TriageReport), and a run.
python openai_agents_app.py            offline: ScriptedModel (no key)
python openai_agents_app.py --live     real model (OPENAI_API_KEY; model from OPENAI_AGENTS_MODEL, default gpt-6-luna)"""
from __future__ import annotations

import os
import sys

from agents import Agent, Runner, function_tool, set_tracing_disabled

import enterprise_tools as et
from scripted_model import ScriptedModel
from seed_incident import seed
from setup_db import create


def explain_error(ctx, error: Exception) -> str:
    """Send precondition failures back to the model in plain words so it can fix its call. The SDK's default message
    is a generic 'An error occurred while running the tool.'; unexpected errors stay generic (no internals leak)."""
    return f"Tool error: {error}" if isinstance(error, et.ToolError) else "An error occurred while running the tool."


@function_tool(failure_error_function=explain_error)
def get_incident(number: str) -> str:
    """Get a ServiceNow incident by number (format INC0010001)."""
    return et.get_incident(number).model_dump_json()


@function_tool(failure_error_function=explain_error)
def query_orders(customer: str, status: str = "any") -> str:
    """Read-only query of customer orders. status: pending, shipped, delivered or any."""
    return et.query_orders(customer, status).model_dump_json()


@function_tool(failure_error_function=explain_error)
def read_contract(name: str) -> str:
    """Read a customer contract file from the contracts folder by file name."""
    return et.read_contract(name).model_dump_json()


INSTRUCTIONS = ("You triage customer-impacting incidents for PaddyMaddy. Use the tools to get the incident, the customer's "
                "pending orders and their contract, then return a TriageReport. Never guess numbers: every figure must come from a tool.")


def build_agent(model=None) -> Agent:
    return Agent(name="Incident triage", instructions=INSTRUCTIONS, tools=[get_incident, query_orders, read_contract],
                 output_type=et.TriageReport, model=model or os.getenv("OPENAI_AGENTS_MODEL", "gpt-6-luna"))


def main(live: bool = False):
    create()
    seed()
    if not live:
        set_tracing_disabled(True)                    # offline: nothing is sent to the OpenAI trace dashboard
    result = Runner.run_sync(build_agent(None if live else ScriptedModel()),
                             "Customer escalation on INC0010201: what is at stake and what do we owe them?")
    for item in result.new_items:
        if item.type == "tool_call_item":
            print("tool call  :", item.raw_item.name, item.raw_item.arguments)
        elif item.type == "tool_call_output_item":
            print("tool result:", str(item.output)[:110])
    print("\nfinal_output is a", type(result.final_output).__name__)
    print(result.final_output.model_dump_json(indent=2))
    return result


if __name__ == "__main__":
    main(live="--live" in sys.argv)
