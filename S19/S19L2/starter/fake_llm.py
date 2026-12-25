"""A deterministic stand-in for a chat model, so every exercise runs offline and gives the same answer each time.

RuleChatModel is a real LangChain chat model (BaseChatModel): it works with .invoke(), LCEL pipes, bind_tools(),
LangGraph and create_agent(). Its "intelligence" is a Python function you pass in (`rules`), which receives the
messages (and the bound tools) and returns the reply. Swap it for a real model with get_chat_model() below.
"""
from __future__ import annotations

import json
import os
import uuid
from typing import Any, Callable

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.utils.function_calling import convert_to_openai_tool


def tool_call(name: str, **args: Any) -> dict:
    return {"name": name, "args": args, "id": "call_" + uuid.uuid4().hex[:8], "type": "tool_call"}


def rough_tokens(text: str) -> int:
    return max(1, len(text) // 4)


class RuleChatModel(BaseChatModel):
    rules: Callable[[list[BaseMessage], list[dict]], Any]
    tools: list[dict] = []
    model_name: str = "rule-model (offline stand-in)"

    @property
    def _llm_type(self) -> str:
        return "rule-chat-model"

    def bind_tools(self, tools, **kwargs):
        return self.model_copy(update={"tools": [convert_to_openai_tool(t) for t in tools]})

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        out = self.rules(messages, self.tools)
        msg = out if isinstance(out, AIMessage) else AIMessage(content=out if isinstance(out, str) else json.dumps(out))
        prompt = sum(rough_tokens(str(m.content)) for m in messages)
        completion = rough_tokens(str(msg.content) + json.dumps([c["args"] for c in msg.tool_calls]))
        msg.usage_metadata = {"input_tokens": prompt, "output_tokens": completion, "total_tokens": prompt + completion}
        msg.response_metadata = {"model_name": self.model_name}
        return ChatResult(generations=[ChatGeneration(message=msg)])


def get_chat_model(rules: Callable, **kwargs) -> BaseChatModel:
    """Offline rule model by default. Set LLM_MODEL (for example openai:gpt-6-luna or anthropic:claude-haiku-5-5)
    and the provider's API key in your environment to use a real model instead (pip install langchain-openai or
    langchain-anthropic first)."""
    name = os.getenv("LLM_MODEL")
    if name:
        from langchain.chat_models import init_chat_model
        return init_chat_model(name, temperature=0, **kwargs)
    return RuleChatModel(rules=rules)
