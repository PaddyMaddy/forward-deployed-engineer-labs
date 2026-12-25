"""MLflow 3 (local, open source): prompt registry with versions and an alias, and traces of every request.

Runs fully offline with a local SQLite store. Open the UI afterwards with: mlflow ui --backend-store-uri sqlite:///mlflow.db
Usage: python mlflow_tracking.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import mlflow
from mlflow.entities import SpanType
from mlflow.tracing.constant import SpanAttributeKey

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from app.pipeline import MODEL, QUESTIONS, build_messages, generate  # noqa: E402
from app.retrieve import retrieve  # noqa: E402

PROMPT = "helpdesk-answer"


def register_prompts() -> None:
    for ver, note in (("v1", "first version"), ("v2", "security rules; keep every step")):
        text = (ROOT / "prompts" / f"helpdesk_{ver}.txt").read_text(encoding="utf-8")
        p = mlflow.genai.register_prompt(name=PROMPT, template=text, commit_message=note,
                                         tags={"author": "paddy@paddymaddy.com", "source_file": f"prompts/helpdesk_{ver}.txt"})
        print(f"registered {p.uri}  ({note})")
    mlflow.genai.set_prompt_alias(PROMPT, alias="production", version=1)


@mlflow.trace(name="retrieve", span_type=SpanType.RETRIEVER)
def traced_retrieve(question: str) -> list[dict]:
    return retrieve(question)


@mlflow.trace(name="chat", span_type=SpanType.CHAT_MODEL)
def traced_generate(messages: list[dict]) -> str:
    r = generate(messages)
    u = r["usage"]
    mlflow.get_current_active_span().set_attributes({
        SpanAttributeKey.CHAT_USAGE: {"input_tokens": u["prompt_tokens"], "output_tokens": u["completion_tokens"], "total_tokens": u["total_tokens"]},
        "model": r["model"]})
    return r["choices"][0]["message"]["content"]


@mlflow.trace(name="helpdesk.answer", span_type=SpanType.CHAIN)
def answer(question: str, alias: str = "production") -> str:
    prompt = mlflow.genai.load_prompt(f"prompts:/{PROMPT}@{alias}")
    mlflow.update_current_trace(tags={"prompt_version": str(prompt.version), "model": MODEL, "user": "paddy"})
    return traced_generate(build_messages(prompt.template, question, traced_retrieve(question)))


if __name__ == "__main__":
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("pm-helpdesk")
    register_prompts()
    for q in QUESTIONS:
        answer(q)
    mlflow.genai.set_prompt_alias(PROMPT, alias="production", version=2)        # promote v2: no code change
    for q in QUESTIONS:
        answer(q)
    mlflow.flush_trace_async_logging()
    traces = mlflow.search_traces(return_type="list", order_by=["timestamp_ms ASC"])
    print(f"\n{'prompt':<7}{'status':<7}{'ms':>5}{'in':>5}{'out':>5}  spans")
    for t in traces:
        u = t.info.token_usage or {}
        spans = " > ".join(s.name for s in t.data.spans)
        print(f"v{t.info.tags.get('prompt_version'):<6}{t.info.state:<7}{t.info.execution_duration:>5}{u.get('input_tokens', 0):>5}{u.get('output_tokens', 0):>5}  {spans}")
