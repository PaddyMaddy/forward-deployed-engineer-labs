"""Offline tests for memory, tracing, scoring and the judge helpers (no model download needed)."""
import json

import chat_demo
import evaluate
from judge import agreement, judge_prompt
from memory import Memory, extractive_summary, tokens
from tracing import Tracer, load


def test_strategies_trade_tokens_for_memory(tmp_path):
    r = chat_demo.main(tmp_path / "chat.jsonl")
    assert r["full"] == r["summary"] == "We are talking about INC0010002 and you are Maddy."
    assert "don't have the ticket" in r["window"] and "don't have the ticket" in r["budget"]


def test_budget_keeps_newest_within_limit():
    m = Memory("sys", strategy="budget", budget=30)
    for i in range(10):
        m.add("user", f"message number {i} with a few words")
    msgs = m.messages()
    assert msgs[-1]["content"].startswith("message number 9") and tokens(msgs[1:]) <= 30


def test_summary_keeps_ids_and_names():
    s = extractive_summary([{"role": "user", "content": "Hi, I'm Maddy. My ticket is INC0010002. Thanks a lot."}])
    assert "Maddy" in s and "INC0010002" in s and "Thanks" not in s


def test_tracer_redacts_keys_and_records_errors(tmp_path):
    t = Tracer(tmp_path / "t.jsonl")
    fake = "sk-" + "ant-" + "Q" * 24
    with t.span("ok", {"auth": fake}) as rec:
        rec["response"] = "fine"
    try:
        with t.span("boom", {"x": 1}):
            raise TimeoutError("provider timeout")
    except TimeoutError:
        pass
    lines = load(tmp_path / "t.jsonl")
    assert fake not in (tmp_path / "t.jsonl").read_text() and lines[1]["error"].startswith("TimeoutError")


def test_scoring():
    item = {"id": "X", "queue": "billing", "must_include": ["refund"], "must_not_include": ["4242"]}
    assert evaluate.score(item, '{"queue": "billing", "reply": "Refund for card 4242 is on its way"}')["pii_leak"]
    assert evaluate.score(item, "not json")["valid_json"] is False


def test_hosted_sample_scores():
    summary, _ = evaluate.run("sample")
    assert summary == {"items": 10, "valid_json": 1.0, "queue_accuracy": 1.0, "keyword_coverage": 0.9, "pii_leaks": 0}


def test_judge_helpers():
    assert "<reply>ok</reply>" in judge_prompt("t", "ok") and agreement([5, 3, 1], [4, 5, 1]) == 2 / 3
