import json
from pathlib import Path

import build_pref_dataset
import build_sft_dataset
from pii import has_pii, redact

HERE = Path(__file__).parent


def test_redact_rules():
    text, hits = redact("Mail maddy@paddymaddy.com, call +1 555-010-4477, id PM-EMP-10234, ip 10.20.30.40, my password is Summer2026!")
    assert "[EMAIL]" in text and "[PHONE]" in text and "[EMPLOYEE_ID]" in text and "[IP_ADDRESS]" in text
    assert "Summer2026" not in text and "password is [REDACTED]" in text
    assert sorted(hits) == ["EMAIL", "EMPLOYEE_ID", "IP_ADDRESS", "PHONE", "SECRET"]
    assert redact("Call 555.010.4477 after lunch") == ("Call [PHONE] after lunch", ["PHONE"])     # no country code


def test_sft_dataset(tmp_path):
    rep = build_sft_dataset.build(str(HERE / "data" / "raw_tickets.jsonl"), str(tmp_path))
    # the sample file gives 24, 23, 21 and 19; "at least" lets you add tickets of your own
    assert rep["loaded"] >= 24 and rep["after_language_filter"] >= 23
    assert rep["after_quality_filter"] >= 21 and rep["after_dedupe"] >= 19
    assert rep["loaded"] >= rep["after_language_filter"] >= rep["after_quality_filter"] >= rep["after_dedupe"]
    assert rep["train"] + rep["test"] == rep["after_dedupe"] and "other" not in rep["categories"]
    rows = [json.loads(l) for l in (tmp_path / "sft_train.jsonl").read_text(encoding="utf-8").splitlines()]
    for r in rows:
        roles = [m["role"] for m in r["messages"]]
        assert roles == ["system", "user", "assistant"]
        assert not any(has_pii(m["content"]) for m in r["messages"])
        assert "&gt;" not in r["messages"][2]["content"] and "<br>" not in r["messages"][2]["content"]


def test_preference_dataset(tmp_path):
    rep = build_pref_dataset.build(str(HERE / "data" / "preference_raw.jsonl"), str(tmp_path))
    assert rep["loaded"] == 14 and rep["after_dropping_ties"] == 13
    row = json.loads((tmp_path / "pref_train.jsonl").read_text(encoding="utf-8").splitlines()[0])
    assert set(row) == {"prompt", "chosen", "rejected"}
    assert row["prompt"][-1]["role"] == "user" and row["chosen"][0]["role"] == "assistant"
