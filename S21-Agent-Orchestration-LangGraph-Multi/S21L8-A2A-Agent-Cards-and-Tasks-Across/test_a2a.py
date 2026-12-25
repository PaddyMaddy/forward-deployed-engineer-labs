import asyncio
import socket
import subprocess
import sys
import time

import pytest

import a2a_client


@pytest.fixture(scope="module")
def port():
    port = next(p for p in range(9560, 9580) if socket.socket().connect_ex(("127.0.0.1", p)))
    proc = subprocess.Popen([sys.executable, "inventory_agent.py", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        if not socket.socket().connect_ex(("127.0.0.1", port)):
            break
        time.sleep(0.2)
    yield port
    proc.terminate()
    proc.wait(timeout=10)


def test_agent_card_is_discoverable(port):
    import httpx
    card = httpx.get(f"http://127.0.0.1:{port}/.well-known/agent-card.json").json()
    assert card["name"] == "PaddyMaddy Inventory Agent" and [s["id"] for s in card["skills"]] == ["check_stock", "reserve_stock"]
    assert card["supportedInterfaces"][0]["protocolVersion"] == "1.0"


def test_tasks_including_input_required(port, capsys):
    asyncio.run(a2a_client.main(port))
    out = capsys.readouterr().out
    assert "state=TASK_STATE_INPUT_REQUIRED" in out and "Reserved 2 x Standard laptop 14-inch." in out
    assert '"free_after": 7' in out and "state=TASK_STATE_REJECTED" in out


def test_microsoft_agent_framework_client(port, capsys):
    import maf_client
    asyncio.run(maf_client.main(port))
    assert '"available": 35' in capsys.readouterr().out
