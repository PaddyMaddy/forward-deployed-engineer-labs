import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import check_alerts  # noqa: E402
from app.monitored_service import quality  # noqa: E402


def test_quality_check():
    kb = ["1. Empty Deleted Items and Junk.\n2. Run File > Tools > Mailbox Cleanup to see the size."]
    assert quality("1. Empty Deleted Items and Junk.", kb) == 1.0
    assert quality("1. Empty Deleted Items and Junk.\n2. Buy more storage.", kb) == 0.5
    assert quality("The assistant is busy right now.", kb) == 0.0


def test_histogram_quantile_matches_promql():
    assert check_alerts.quantile(0.5, [(0.1, 5), (0.2, 10), (float("inf"), 10)]) == 0.1
    assert round(check_alerts.quantile(0.75, [(0.1, 5), (0.2, 10), (float("inf"), 10)]), 3) == 0.15


def test_alert_rules_file():
    rules = yaml.safe_load((ROOT / "alerts" / "rules.yml").read_text(encoding="utf-8"))["groups"][0]["rules"]
    assert [r["alert"] for r in rules] == ["LLMErrorRateHigh", "LLMLatencyP95High", "LLMSpendBurn", "AnswerQualityLow"]


def test_lab_end_to_end():
    port = next(p for p in range(9653, 9660) if socket.socket().connect_ex(("127.0.0.1", p)) != 0)
    proc = subprocess.Popen([sys.executable, str(ROOT / "run_lab.py"), "--port", str(port), "--hold", "8"], cwd=ROOT,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        m = None
        for _ in range(60):
            time.sleep(0.25)
            try:
                body = urllib.request.urlopen(f"http://127.0.0.1:{port}/metrics", timeout=2).read().decode()
            except OSError:
                continue
            if "helpdesk_requests_total" in body:
                time.sleep(0.5)
                m = check_alerts.evaluate(check_alerts.scrape(f"http://127.0.0.1:{port}/metrics"))
                if sum(m["routes"].values()) == 30:
                    break
        assert m and sum(m["routes"].values()) == 30 and m["routes"]["cache"] == 4
        assert m["error_rate"] > 0.05 and m["quality_mean"] < 0.85 and m["cost_usd"] > 0
    finally:
        proc.kill()
