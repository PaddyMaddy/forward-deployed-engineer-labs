import asyncio
import json
import os
import socket
import subprocess
import sys
import time

import pytest
from mcp import Client, MCPError
from mcp.types import ElicitResult

import tickets_server as ts


def run(coro):
    return asyncio.run(coro)


def approver(answer):
    async def cb(context, params):
        return ElicitResult(action="accept", content={"approve": True, "resolution_code": "workaround"}) if answer else ElicitResult(action="decline")
    return cb


def test_tools_annotations_and_schemas():
    async def go():
        async with Client(ts.mcp) as c:
            return {t.name: t for t in (await c.list_tools()).tools}
    tools = run(go())
    assert tools["close_ticket"].annotations.destructive_hint is True and tools["search_tickets"].annotations.read_only_hint is True
    assert tools["get_ticket"].input_schema["properties"]["number"]["pattern"] == r"^INC\d{7}$"
    assert "approval" not in tools["close_ticket"].input_schema["properties"]     # filled by the server, never by the model
    assert tools["search_tickets"].input_schema["properties"]["limit"]["maximum"] == 20


def test_close_needs_a_human_yes():
    async def go(answer, number):
        async with Client(ts.mcp, elicitation_callback=approver(answer)) as c:
            return await c.call_tool("close_ticket", {"number": number})
    denied = run(go(False, "INC0010001"))
    assert denied.is_error and ts.TICKETS["INC0010001"]["state"] != "Closed"
    ok = run(go(True, "INC0010001"))
    assert ok.structured_content["state"] == "Closed" and "workaround" in ok.structured_content["work_notes"][-1]


def test_no_approval_capability_fails_closed():
    async def go():
        async with Client(ts.mcp) as c:                      # a host that cannot ask the user
            return await c.call_tool("close_ticket", {"number": "INC0010003"})
    with pytest.raises(Exception):
        run(go())
    assert ts.TICKETS["INC0010003"]["state"] == "New"


def test_audit_log_records_metadata_not_content():
    before = ts.AUDIT.read_text().count("\n") if ts.AUDIT.exists() else 0
    async def go():
        async with Client(ts.mcp) as c:
            await c.call_tool("add_work_note", {"number": "INC0010004", "note": "secret-ish customer detail"})
    run(go())
    last = json.loads(ts.AUDIT.read_text().splitlines()[-1])
    assert ts.AUDIT.read_text().count("\n") == before + 1 and last["args"] == {"number": "INC0010004", "chars": 26}
    assert "secret-ish" not in ts.AUDIT.read_text()


def free_port():
    for port in range(9530, 9560):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)):
                return port


def test_http_bearer_tokens_and_scopes():
    import httpx2
    from mcp.client.streamable_http import streamable_http_client
    port = free_port()
    env = dict(os.environ, MCP_DEMO_TOKENS="r=tickets:read;w=tickets:read tickets:write")
    p = subprocess.Popen([sys.executable, "tickets_server.py", "--http", str(port)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            with socket.socket() as s:
                if not s.connect_ex(("127.0.0.1", port)):
                    break
            time.sleep(0.2)
        import httpx
        assert httpx.post(f"http://127.0.0.1:{port}/mcp", json={}).status_code == 401
        async def call(token, tool, args):
            async with httpx2.AsyncClient(headers={"Authorization": f"Bearer {token}"}) as hc:
                async with Client(streamable_http_client(f"http://127.0.0.1:{port}/mcp", http_client=hc)) as c:
                    return await c.call_tool(tool, args)
        assert not run(call("r", "search_tickets", {"query": "laptop"})).is_error
        r = run(call("r", "add_work_note", {"number": "INC0010004", "note": "needs write"}))
        assert r.is_error and "missing scope tickets:write" in r.content[0].text
        assert not run(call("w", "add_work_note", {"number": "INC0010004", "note": "needs write"})).is_error
    finally:
        p.terminate()
        p.wait(timeout=10)
