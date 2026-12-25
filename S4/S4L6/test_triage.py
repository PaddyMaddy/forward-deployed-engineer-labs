import subprocess
import sys
import time
from pathlib import Path

import pytest

import triage

HERE = Path(__file__).parent


@pytest.fixture(scope="module")
def servers():
    subprocess.run([sys.executable, "make_certs.py"], cwd=HERE, check=True, capture_output=True)
    p = subprocess.Popen([sys.executable, "tls_servers.py"], cwd=HERE, stdout=subprocess.PIPE, text=True)
    p.stdout.readline(); time.sleep(0.2)
    yield
    p.terminate()


def test_dns_layer():
    assert triage.check("https://tickets.paddymaddy.invalid/health", None)[:2] == ("dns", False)


def test_tcp_layer(servers):
    assert triage.check("https://localhost:8450/", None)[:2] == ("tcp", False)


def test_tls_layer(servers):
    layer, ok, detail = triage.check("https://localhost:8444/", str(HERE / "certs/ca.crt"))
    assert (layer, ok) == ("tls", False) and "expired" in detail


def test_healthy(servers):
    layer, ok, detail = triage.check("https://localhost:8443/", str(HERE / "certs/ca.crt"))
    assert ok and detail.startswith("HTTP 200")
