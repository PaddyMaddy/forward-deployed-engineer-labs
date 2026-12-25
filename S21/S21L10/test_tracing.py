import os
import shutil
import socket
import subprocess
import sys
import time

import pytest

import trace_report


@pytest.fixture(scope="module")
def traced():
    shutil.rmtree("traces", ignore_errors=True)
    port = next(p for p in range(9586, 9600) if socket.socket().connect_ex(("127.0.0.1", p)))
    col = subprocess.Popen([sys.executable, "local_collector.py", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        if not socket.socket().connect_ex(("127.0.0.1", port)):
            break
        time.sleep(0.2)
    env = dict({k: v for k, v in os.environ.items() if k != "LANGSMITH_PROJECT"}, LANGSMITH_TRACING="true", LANGSMITH_ENDPOINT=f"http://127.0.0.1:{port}", LANGSMITH_AGENT_ID="test", LANGSMITH_AGENT_ENVIRONMENT="local",
               LANGSMITH_API_KEY="lsv2" + "_pt_" + "0" * 24, LANGSMITH_DISABLE_RUN_COMPRESSION="true")
    out = {}
    try:
        for args in (["--config", "A", "--buggy"], ["--config", "A"], ["--config", "B"]):
            out[" ".join(args)] = subprocess.run([sys.executable, "agent.py", *args], env=env, capture_output=True, text=True, timeout=90).stdout
        time.sleep(1)
    finally:
        col.terminate()
        col.wait(timeout=10)
    return out


def test_bug_is_visible_in_the_trace(traced, capsys):
    assert "T-201: FAILED KeyError: 'so-1002'" in traced["--config A --buggy"]
    trace_report.tree(1)
    tree = capsys.readouterr().out
    assert "tool  lookup_order" in tree and "ERROR: KeyError: 'so-1002'" in tree


def test_fixed_agent_answers_every_ticket(traced):
    assert "FAILED" not in traced["--config A"] and "refund of USD 1,250 recorded for SO-1002" in traced["--config A"]


def test_tuned_config_is_much_cheaper_for_the_same_answers(traced, capsys):
    assert traced["--config A"] == traced["--config B"]
    trace_report.costs()
    rows = {l.split()[0] + (" (buggy)" if "(buggy)" in l else ""): l.split() for l in capsys.readouterr().out.splitlines()[1:]}
    cost_a, cost_b = float(rows["A"][-1]), float(rows["B"][-1])
    assert rows["A"][2] == rows["B"][2] == "17" and cost_b < cost_a / 20
