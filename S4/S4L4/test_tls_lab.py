import ssl
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

HERE = Path(__file__).parent


@pytest.fixture(scope="module")
def servers():
    subprocess.run([sys.executable, "make_certs.py"], cwd=HERE, check=True, capture_output=True)
    p = subprocess.Popen([sys.executable, "tls_servers.py"], cwd=HERE, stdout=subprocess.PIPE, text=True)
    p.stdout.readline()
    time.sleep(0.2)
    yield
    p.terminate()


def fetch(port):
    ctx = ssl.create_default_context(cafile=str(HERE / "certs" / "ca.crt"))
    return urllib.request.urlopen(f"https://localhost:{port}/", context=ctx, timeout=5).read().decode()


def test_good_certificate(servers):
    assert "hello" in fetch(8443)


def test_expired_certificate(servers):
    with pytest.raises(Exception) as e:
        fetch(8444)
    assert "expired" in str(e.value)


def test_wrong_host(servers):
    with pytest.raises(Exception) as e:
        fetch(8445)
    assert "match" in str(e.value) or "mismatch" in str(e.value)


def test_diagnose_script_layers(servers):
    ok = subprocess.run(["bash", "diagnose.sh", "localhost", "8443", "/", "certs/ca.crt"], cwd=HERE, capture_output=True, text=True)
    assert ok.returncode == 0 and "status=200" in ok.stdout
    bad = subprocess.run(["bash", "diagnose.sh", "localhost", "8444", "/", "certs/ca.crt"], cwd=HERE, capture_output=True, text=True)
    assert bad.returncode == 3 and "expired" in bad.stdout
    closed = subprocess.run(["bash", "diagnose.sh", "localhost", "8499"], cwd=HERE, capture_output=True, text=True)
    assert closed.returncode == 2
