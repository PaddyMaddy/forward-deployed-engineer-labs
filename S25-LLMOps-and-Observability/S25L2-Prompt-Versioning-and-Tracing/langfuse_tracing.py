"""Langfuse (Python SDK v5, OpenTelemetry-based): managed prompts with labels, traces with generations, token usage,
user and session ids. Needs LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_BASE_URL (Langfuse Cloud or self-hosted).
Usage: python langfuse_tracing.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from langfuse import get_client, observe, propagate_attributes

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from app.pipeline import MODEL, QUESTIONS, build_messages, generate  # noqa: E402
from app.retrieve import retrieve  # noqa: E402

langfuse = get_client()
PROMPT = "helpdesk-answer"


def push_prompts() -> None:
    """Each create_prompt call with the same name makes a new version; the label decides what production fetches."""
    for ver, labels in (("v1", []), ("v2", ["production"])):
        text = (ROOT / "prompts" / f"helpdesk_{ver}.txt").read_text(encoding="utf-8")
        langfuse.create_prompt(name=PROMPT, prompt=text, labels=labels, type="text",
                               config={"model": MODEL, "temperature": 0}, commit_message=f"helpdesk {ver}")


@observe(as_type="retriever")
def traced_retrieve(question: str) -> list[dict]:
    return retrieve(question)


def traced_generate(messages: list[dict], prompt) -> str:
    with langfuse.start_as_current_observation(as_type="generation", name="chat", model=MODEL, input=messages,
                                               model_parameters={"temperature": 0}, prompt=prompt) as gen:
        r = generate(messages)
        u = r["usage"]
        gen.update(output=r["choices"][0]["message"]["content"],
                   usage_details={"input": u["prompt_tokens"], "output": u["completion_tokens"]})
        return r["choices"][0]["message"]["content"]


@observe(name="helpdesk.answer")
def answer(question: str, user_id: str, session_id: str) -> str:
    prompt = langfuse.get_prompt(PROMPT, label="production", cache_ttl_seconds=60)     # cached client-side
    with propagate_attributes(user_id=user_id, session_id=session_id, tags=["helpdesk"], version=f"prompt-v{prompt.version}"):
        text = prompt.compile(context="{{context}}")              # variables are filled by build_messages below
        return traced_generate(build_messages(text, question, traced_retrieve(question)), prompt)


if __name__ == "__main__":
    push_prompts()
    for i, q in enumerate(QUESTIONS):
        print(answer(q, user_id="paddy", session_id=f"pm-session-{i // 2}"))
    langfuse.flush()                                              # short scripts must flush before exit
