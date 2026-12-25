"""Turn remote capabilities into LangChain tools: MCP tools (any MCP server) and an A2A agent (any A2A server).
In process here (no ports); point them at real servers by passing a URL / StdioServerParameters instead."""
from __future__ import annotations

import asyncio
import json

import httpx
from a2a.client import ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest
from google.protobuf.json_format import MessageToDict
from langchain_core.tools import StructuredTool
from mcp import Client


def mcp_tools(server) -> list[StructuredTool]:
    """One LangChain tool per MCP tool, with the server's own JSON schema (what langchain-mcp-adapters does)."""
    async def listing():
        async with Client(server) as c:
            return (await c.list_tools()).tools

    def make(t):
        async def call(**kwargs):
            async with Client(server) as c:
                r = await c.call_tool(t.name, kwargs)
            text = json.dumps(r.structured_content) if r.structured_content else r.content[0].text
            return ("ERROR: " + text) if r.is_error else text
        return StructuredTool.from_function(coroutine=call, name=t.name, description=t.description or t.name, args_schema=t.input_schema)
    return [make(t) for t in asyncio.run(listing())]


def a2a_tool(app, card, name: str, description: str) -> StructuredTool:
    """Ask a remote A2A agent; returns its final state, reply and artifacts as JSON."""
    async def ask(request: str) -> str:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app)) as hc:
            client = await create_client(agent=card, client_config=ClientConfig(streaming=False, httpx_client=hc))
            last = None
            async for chunk in client.send_message(SendMessageRequest(message=new_text_message(request, role=Role.ROLE_USER))):
                last = MessageToDict(chunk).get("task")
        arts = [p.get("data") or p.get("text") for a in last.get("artifacts", []) for p in a["parts"]]
        reply = last["status"].get("message", {}).get("parts", [{}])[0].get("text", "")
        return json.dumps({"state": last["status"]["state"], "reply": reply, "artifacts": arts})
    return StructuredTool.from_function(coroutine=ask, name=name, description=description)
