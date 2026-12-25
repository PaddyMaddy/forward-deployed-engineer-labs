"""The same three tools for the Claude Agent SDK: in-process MCP tools (@tool + create_sdk_mcp_server), an allowlist,
a permission callback and structured output with the TriageReport JSON schema.
python claude_agent_app.py --local    list and call the tools over MCP in process, exactly as Claude would (offline)
python claude_agent_app.py            run the agent (needs the Claude Code CLI bundled with the SDK and ANTHROPIC_API_KEY)"""
from __future__ import annotations

import asyncio
import json
import sys
from typing import Annotated, Any

from claude_agent_sdk import (ClaudeAgentOptions, PermissionResultAllow, PermissionResultDeny, ResultMessage, ToolAnnotations,
                              create_sdk_mcp_server, query, tool)

import enterprise_tools as et


def ok(model) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": model.model_dump_json()}]}


def failed(e: Exception) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": f"Tool error: {e}"}], "is_error": True}


@tool("get_incident", "Get a ServiceNow incident by number (format INC0010001).",
      {"number": Annotated[str, "Incident number, e.g. INC0010201"]}, annotations=ToolAnnotations(readOnlyHint=True))
async def get_incident(args):
    try:
        return ok(et.get_incident(args["number"]))
    except Exception as e:
        return failed(e)


@tool("query_orders", "Read-only query of a customer's orders.",
      {"type": "object", "properties": {"customer": {"type": "string"},
                                        "status": {"type": "string", "enum": ["pending", "shipped", "delivered", "any"]}},
       "required": ["customer"]}, annotations=ToolAnnotations(readOnlyHint=True))
async def query_orders(args):
    try:
        return ok(et.query_orders(args["customer"], args.get("status", "any")))
    except Exception as e:
        return failed(e)


@tool("read_contract", "Read a customer contract from the contracts folder by file name.",
      {"name": Annotated[str, "File name, e.g. acme-retail-sample-contract.md"]}, annotations=ToolAnnotations(readOnlyHint=True))
async def read_contract(args):
    try:
        return ok(et.read_contract(args["name"]))
    except Exception as e:
        return failed(e)


SERVER = create_sdk_mcp_server(name="paddymaddy", version="1.0.0", tools=[get_incident, query_orders, read_contract])
ALLOWED = ["mcp__paddymaddy__get_incident", "mcp__paddymaddy__query_orders", "mcp__paddymaddy__read_contract"]


async def only_our_tools(tool_name: str, tool_input: dict, context) -> PermissionResultAllow | PermissionResultDeny:
    """Second line of defence: anything that is not one of our three read-only tools is denied."""
    if tool_name in ALLOWED:
        return PermissionResultAllow()
    return PermissionResultDeny(message=f"{tool_name} is not allowed in the triage agent")


OPTIONS = ClaudeAgentOptions(
    model="claude-haiku-5-5",
    system_prompt="You triage customer-impacting incidents for PaddyMaddy. Every figure must come from a tool.",
    mcp_servers={"paddymaddy": SERVER},
    tools=[],                                   # no built-in tools (Bash, Read, Edit...): only our MCP tools
    allowed_tools=ALLOWED,
    can_use_tool=only_our_tools,
    max_turns=8,
    output_format={"type": "json_schema", "schema": et.TriageReport.model_json_schema()},
)


async def main():
    from seed_incident import seed
    from setup_db import create
    create()
    seed()
    async for message in query(prompt="Customer escalation on INC0010201: what is at stake and what do we owe them?", options=OPTIONS):
        if isinstance(message, ResultMessage):
            report = et.TriageReport.model_validate(message.structured_output)
            print(report.model_dump_json(indent=2))
            print(f"turns={message.num_turns} cost_usd={message.total_cost_usd}")


async def local_check():
    """Talk to the in-process MCP server with the MCP Python SDK client: the same tools/list and tools/call Claude uses."""
    from mcp import Client
    from seed_incident import seed
    from setup_db import create
    create()
    seed()
    async with Client(SERVER["instance"]) as c:
        for t in (await c.list_tools()).tools:
            print(f"mcp__paddymaddy__{t.name}  input_schema={json.dumps(t.input_schema)}  readOnly={t.annotations.read_only_hint}")
        for name, args in [("get_incident", {"number": "INC0010201"}), ("query_orders", {"customer": "Acme Retail (sample)", "status": "pending"}),
                           ("read_contract", {"name": "../internal-note.txt"})]:
            r = await c.call_tool(name, args)
            print(f"call {name}{json.dumps(args)} -> is_error={r.is_error} {r.content[0].text[:90]}")
    print("output_format schema fields:", ", ".join(OPTIONS.output_format["schema"]["properties"]))


if __name__ == "__main__":
    asyncio.run(local_check() if "--local" in sys.argv else main())
