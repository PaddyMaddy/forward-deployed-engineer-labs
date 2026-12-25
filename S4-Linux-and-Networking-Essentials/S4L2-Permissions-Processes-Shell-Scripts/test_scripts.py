import subprocess
from pathlib import Path

HERE = Path(__file__).parent


def run(*args):
    return subprocess.run(["bash", *args], capture_output=True, text=True, cwd=HERE)


def test_log_summary_counts_and_fails_on_5xx():
    r = run("scripts/log_summary.sh", "data/nginx-access-sample.txt")
    assert r.returncode == 1
    assert "3 10.20.1.31" in r.stdout.replace("      ", " ").replace("  ", " ")
    assert "3 /api/search" in " ".join(r.stdout.split())
    assert "Error rate: 3/12" in r.stdout
    assert r.stdout.split("== Slowest 3 requests (seconds)\n")[1].startswith("60.000")


def test_log_summary_needs_a_file():
    assert run("scripts/log_summary.sh", "missing.log").returncode == 2


def test_service_check_reports_down():
    r = run("scripts/service_check.sh", "no-such-process-xyz", "65530", "http://127.0.0.1:65530/health")
    assert r.returncode == 1 and r.stdout.count("[FAIL]") == 3
