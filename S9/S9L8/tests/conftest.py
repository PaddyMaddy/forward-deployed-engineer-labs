"""Integration test harness: a real HTTP server (uvicorn), a real worker process and a Redis-protocol server.

The Redis server is fakeredis' TcpFakeServer (speaks the Redis protocol on a TCP port, no install needed);
set TEST_REDIS_URL to use a real Redis instead. TEST_PORTS=9260-9299 limits the ports used (default: any free port).
"""
import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import httpx
import pytest
import redis

ROOT = Path(__file__).resolve().parent.parent


def free_port() -> int:
    if os.getenv("TEST_PORTS"):
        lo, hi = (int(x) for x in os.environ["TEST_PORTS"].split("-"))
        for p in range(lo, hi + 1):
            with socket.socket() as s:
                if s.connect_ex(("127.0.0.1", p)) != 0:
                    return p
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def redis_url():
    if os.getenv("TEST_REDIS_URL"):
        yield os.environ["TEST_REDIS_URL"]
        return
    from fakeredis import TcpFakeServer
    port = free_port()
    server = TcpFakeServer(("127.0.0.1", port), server_type="redis")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"redis://127.0.0.1:{port}/0"
    server.shutdown()


@pytest.fixture(scope="session")
def r(redis_url):
    return redis.Redis.from_url(redis_url, decode_responses=True)


@pytest.fixture(scope="session")
def base_url(redis_url):
    port = free_port()
    env = {**os.environ, "REDIS_URL": redis_url, "PYTHONUNBUFFERED": "1"}
    api = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port), "--log-level", "warning"],
                           cwd=ROOT, env=env)
    worker = subprocess.Popen([sys.executable, "worker.py"], cwd=ROOT, env=env, stdout=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try:
            if httpx.get(f"{url}/openapi.json", timeout=0.5).status_code == 200:
                break
        except httpx.TransportError:
            time.sleep(0.1)
    else:
        api.kill(); worker.kill()
        pytest.fail("API did not start")
    yield url
    for p in (api, worker):
        p.terminate()
        p.wait(timeout=10)
