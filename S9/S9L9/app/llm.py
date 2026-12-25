"""The LLM chain: prompt | chat model | output parser (LangChain Expression Language).

Provider "local" uses RuleBasedChatModel: a tiny, deterministic chat model written against LangChain's
BaseChatModel interface. It needs no key and no network, streams word by word like a real model, and lets the
API, its tests and this lecture run anywhere. Set LLM_PROVIDER=anthropic or openai (plus LLM_MODEL and the
provider's API key in your environment) to use a real model through the same chain.
"""
from __future__ import annotations

import re
from collections.abc import Iterator
from typing import Any

from langchain_core.callbacks import CallbackManagerForLLMRun
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, AIMessageChunk, BaseMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable

from app.config import Settings

PROMPT = ChatPromptTemplate.from_messages([
    ("system", ("You summarise service-desk tickets for an on-call engineer. One sentence, at most {max_words} words. "
                "Then 'Category:' and 'Priority:' on the same line.")),
    ("human", "Title: {title}\nDescription: {description}"),
])
CATEGORIES = {"network": ("vpn", "wifi", "dns", "network"), "access": ("password", "login", "mfa", "locked"),
              "hardware": ("laptop", "battery", "printer", "monitor"), "payroll": ("payroll", "salary", "payslip")}


class RuleBasedChatModel(BaseChatModel):
    """Deterministic stand-in for a chat model (for local runs and tests)."""

    def _answer(self, messages: list[BaseMessage]) -> str:
        human = messages[-1].content if messages else ""
        title = re.search(r"Title: (.*)", human)
        desc = re.search(r"Description: (.*)", human, re.DOTALL)
        text = f"{title.group(1) if title else ''}. {desc.group(1) if desc else ''}".strip(" .")
        words = text.split()
        limit = int(m.group(1)) if (m := re.search(r"at most (\d+) words", messages[0].content)) else 40
        low = text.lower()
        cat = next((c for c, keys in CATEGORIES.items() if any(k in low for k in keys)), "general")
        prio = "P1" if any(k in low for k in ("down", "outage", "swelling")) else "P2" if "every" in low else "P3"
        return f"{' '.join(words[:limit]).rstrip('.')}. Category: {cat}. Priority: {prio}."

    def _generate(self, messages: list[BaseMessage], stop: list[str] | None = None,
                  run_manager: CallbackManagerForLLMRun | None = None, **kwargs: Any) -> ChatResult:
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=self._answer(messages)))])

    def _stream(self, messages: list[BaseMessage], stop: list[str] | None = None,
                run_manager: CallbackManagerForLLMRun | None = None, **kwargs: Any) -> Iterator[ChatGenerationChunk]:
        for i, word in enumerate(self._answer(messages).split(" ")):
            chunk = ChatGenerationChunk(message=AIMessageChunk(content=("" if i == 0 else " ") + word))
            if run_manager:
                run_manager.on_llm_new_token(chunk.message.content, chunk=chunk)
            yield chunk

    @property
    def _llm_type(self) -> str:
        return "rule-based-demo"


def chat_model(settings: Settings) -> BaseChatModel:
    if settings.llm_provider == "anthropic":
        from langchain_anthropic import ChatAnthropic  # pip install langchain-anthropic; ANTHROPIC_API_KEY
        return ChatAnthropic(model=settings.llm_model, max_tokens=200, timeout=30, max_retries=2)
    if settings.llm_provider == "openai":
        from langchain_openai import ChatOpenAI  # pip install langchain-openai; OPENAI_API_KEY
        return ChatOpenAI(model=settings.llm_model, max_tokens=200, timeout=30, max_retries=2)
    return RuleBasedChatModel()


def build_chain(settings: Settings) -> Runnable:
    return (PROMPT.partial(max_words=str(settings.max_summary_words)) | chat_model(settings) | StrOutputParser()).with_config(
        run_name="ticket_summary")
