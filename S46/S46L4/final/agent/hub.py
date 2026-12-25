"""One place for the agent to reach all MCP servers: discovers their tools and routes each call to the right server.

Default: the three servers in-process, wired to the local mocks (no ports). AGENT_MCP=stdio starts them as separate
processes over stdio, the way an MCP host does (then the mocks or real systems must be reachable).
"""
from __future__ import annotations

import os
import sys
from contextlib import AsyncExitStack

from mcp import Client, StdioServerParameters

from servers.common import ROOT, payload

from . import tracing


class Hub:
    def __init__(self):
        self.stack, self.clients, self.catalog = AsyncExitStack(), {}, {}

    async def __aenter__(self) -> "Hub":
        if os.getenv("AGENT_MCP") == "stdio":
            targets = {n: StdioServerParameters(command=sys.executable, args=["-m", f"servers.{m}"], cwd=str(ROOT), env=dict(os.environ))
                       for n, m in [("servicenow", "servicenow_mcp"), ("sap", "sap_mcp"), ("warranty", "soap_mcp")]}
        else:
            from servers.inprocess import servers
            targets = servers()
        for name, target in targets.items():
            c = await self.stack.enter_async_context(Client(target))
            self.clients[name] = c
            for t in (await c.list_tools()).tools:
                self.catalog[t.name] = {"server": name, "read_only": bool(t.annotations and t.annotations.read_only_hint),
                                        "description": t.description}
        return self

    async def __aexit__(self, *exc) -> None:
        await self.stack.aclose()

    async def call(self, tool: str, args: dict):
        if tool not in self.catalog:
            raise KeyError(f"no MCP tool named {tool}")
        info = self.catalog[tool]
        with tracing.observe("tool", tool, input=args, metadata={"server": info["server"], "read_only": info["read_only"]}) as obs:
            result = await self.clients[info["server"]].call_tool(tool, args)
            out = {"error": result.content[0].text} if result.is_error else payload(result)
            obs.update(output=out, level="ERROR" if result.is_error else "DEFAULT")
            return out
