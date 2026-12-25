"""LangSmith: traces with @traceable (run types chain, retriever, llm), prompts in the Prompt Hub with tags.
Needs LANGSMITH_API_KEY and LANGSMITH_TRACING=true (LANGSMITH_ENDPOINT for the EU region or self-hosted).
Usage: python langsmith_tracing.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate
from langsmith import Client, traceable

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from app.pipeline import MODEL, QUESTIONS, build_messages, generate  # noqa: E402
from app.retrieve import retrieve  # noqa: E402

client = Client()
PROMPT = "helpdesk-answer"


def push_prompt() -> None:
    text = (ROOT / "prompts" / "helpdesk_v2.txt").read_text(encoding="utf-8").replace("{{context}}", "{context}")
    template = ChatPromptTemplate.from_messages([("system", text), ("user", "{question}")])
    url = client.push_prompt(PROMPT, object=template, commit_tags=["production"], description="PaddyMaddy helpdesk answer prompt")
    print("pushed", url)


@traceable(run_type="retriever")
def traced_retrieve(question: str) -> list[dict]:
    return [{"page_content": d["text"], "type": "Document", "metadata": {"id": d["id"]}} for d in retrieve(question)]


@traceable(run_type="llm", metadata={"ls_provider": "openai", "ls_model_name": MODEL})
def traced_generate(messages: list[dict]) -> dict:
    return generate(messages)                     # returning the OpenAI-shaped dict lets LangSmith read token usage


@traceable(name="helpdesk.answer", tags=["helpdesk"])
def answer(question: str) -> str:
    template = client.pull_prompt(f"{PROMPT}:production")
    system = template.messages[0].prompt.template.replace("{context}", "{{context}}")
    docs = [{"id": d["metadata"]["id"], "text": d["page_content"]} for d in traced_retrieve(question)]
    return traced_generate(build_messages(system, question, docs))["choices"][0]["message"]["content"]


if __name__ == "__main__":
    push_prompt()
    for q in QUESTIONS:
        print(answer(q, langsmith_extra={"metadata": {"user_id": "paddy"}}))
