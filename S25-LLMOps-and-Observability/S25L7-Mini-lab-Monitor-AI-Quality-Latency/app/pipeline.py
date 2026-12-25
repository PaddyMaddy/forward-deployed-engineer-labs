"""The helpdesk pipeline without any tracing: retrieve -> fill the prompt -> call the model. Each LLMOps tool wraps these."""
from __future__ import annotations

from app.fake_llm import FakeChatModel
from app.retrieve import retrieve

LLM = FakeChatModel()
MODEL = "gpt-5.4-mini"


def build_messages(template: str, question: str, docs: list[dict]) -> list[dict]:
    context = "\n\n".join(d["text"] for d in docs) or "(no matching article)"
    return [{"role": "system", "content": template.replace("{{context}}", context)}, {"role": "user", "content": question}]


def generate(messages: list[dict]) -> dict:
    return LLM.create(model=MODEL, messages=messages, temperature=0)


QUESTIONS = ["My VPN keeps dropping when I work from home.", "Outlook says my mailbox is full.",
             "How long does SharePoint access last once approved?"]
