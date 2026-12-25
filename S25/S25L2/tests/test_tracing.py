import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.fake_llm import FakeAPIError, FakeChatModel  # noqa: E402
from app.pipeline import build_messages  # noqa: E402
from app.retrieve import retrieve  # noqa: E402


def test_pipeline_parts():
    docs = retrieve("My VPN keeps dropping when I work from home.")
    assert docs[0]["id"] == "KB-001"
    msgs = build_messages((ROOT / "prompts" / "helpdesk_v2.txt").read_text(encoding="utf-8"), "vpn?", docs)
    r = FakeChatModel(base_ms=0).create(model="m", messages=msgs)
    assert r["choices"][0]["message"]["content"].startswith("1. Open the GlobalProtect client")
    assert r["usage"]["total_tokens"] == r["usage"]["prompt_tokens"] + r["usage"]["completion_tokens"]


def test_fake_failures():
    llm = FakeChatModel(base_ms=0, fail_on={2: "429"})
    llm.create(model="m", messages=[{"role": "user", "content": "x"}])
    try:
        llm.create(model="m", messages=[{"role": "user", "content": "x"}])
        raise AssertionError("expected a 429")
    except FakeAPIError as e:
        assert e.status == 429


def test_mlflow_prompts_and_traces(tmp_path, monkeypatch):
    import mlflow
    import mlflow_tracking as mt
    monkeypatch.chdir(tmp_path)
    mlflow.set_tracking_uri(f"sqlite:///{tmp_path / 'mlflow.db'}")
    mlflow.set_experiment("test")
    mt.register_prompts()
    for q in mt.QUESTIONS:
        mt.answer(q)
    mlflow.genai.set_prompt_alias(mt.PROMPT, alias="production", version=2)
    for q in mt.QUESTIONS:
        mt.answer(q)
    mlflow.flush_trace_async_logging()
    traces = mlflow.search_traces(return_type="list", order_by=["timestamp_ms ASC"])
    assert [t.info.tags["prompt_version"] for t in traces] == ["1"] * 3 + ["2"] * 3
    assert traces[0].info.token_usage["total_tokens"] > 0
