"""The same onboarding job with the Claude Agent SDK: in-process MCP tools, no built-in tools, and a permission
callback that asks a person before send_email. Needs ANTHROPIC_API_KEY (the SDK bundles the Claude Code CLI)."""
import asyncio
import json
import sys

from claude_agent_sdk import (ClaudeAgentOptions, PermissionResultAllow, PermissionResultDeny, ResultMessage, create_sdk_mcp_server,
                              query, tool)

import onboarding_tools as ot
from onboarding_agent import SYSTEM


def wrap(t):
    @tool(t.name, t.description, t.args_schema.model_json_schema())
    async def handler(args):
        return {"content": [{"type": "text", "text": str(t.invoke(args))}]}
    return handler


SERVER = create_sdk_mcp_server(name="onboarding", version="1.0.0", tools=[wrap(t) for t in ot.TOOLS])
NAMES = [f"mcp__onboarding__{t.name}" for t in ot.TOOLS]


async def ask_human(tool_name, tool_input, context):
    if tool_name == "mcp__onboarding__send_email":
        print(f"Approve email to {tool_input['to']}: {tool_input['subject']}? [y/N] ", end="")
        if input().strip().lower() != "y":
            return PermissionResultDeny(message="Reviewer held the email")
    return PermissionResultAllow() if tool_name in NAMES else PermissionResultDeny(message="not allowed")


OPTIONS = ClaudeAgentOptions(model="claude-haiku-5-5", system_prompt=SYSTEM, mcp_servers={"onboarding": SERVER}, tools=[],
                             allowed_tools=[n for n in NAMES if not n.endswith("send_email")],   # send_email goes to ask_human
                             can_use_tool=ask_human, max_turns=15)


async def main(request: str):
    async for msg in query(prompt=request, options=OPTIONS):
        if isinstance(msg, ResultMessage):
            print(msg.result, f"(turns={msg.num_turns}, cost_usd={msg.total_cost_usd})")


if __name__ == "__main__":
    ot.reset()
    req = sys.argv[1] if len(sys.argv) > 1 else "Onboard Jordan Lee (sample) as finance analyst starting 12/07/2026, manager Maddy."
    asyncio.run(main(req))
    print("verify:", ot.verify(req) or "DONE")
