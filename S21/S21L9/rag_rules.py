"""Offline stand-in for the LLM in every agent: which tool to call (by topic words) and how to answer (it returns the
retrieved passages with their [source] ids, so an answer is only right when retrieval found the fact).
A real model picks the tool and writes the answer from the prompt."""
import re

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from fake_llm import tool_call

PRODUCT_WORDS = r"ticket copilot|invoice matcher|paddymaddy connect|erp|seat"
POLICY_WORDS = r"leave|meal|incident|p1|password|contractor|access valid|how long"


def passages(text: str) -> str:
    return " ".join(f"{line} [{src}]" for src, line in re.findall(r"^\[(.+?)\] (.+)$", text, re.M))


def rag_rules(messages, tools):
    question = next(m.content for m in messages if isinstance(m, HumanMessage))
    results = [m for m in messages if isinstance(m, ToolMessage)]
    names = [t["function"]["name"] for t in tools]
    if not results:
        calls = []
        if "search_products" in names and re.search(PRODUCT_WORDS, question, re.I):
            calls.append(tool_call("search_products", query=question))
        if "search_policies" in names and (re.search(POLICY_WORDS, question, re.I) or not calls):
            calls.append(tool_call("search_policies", query=question))
        return AIMessage("", tool_calls=calls)
    return " ".join(passages(r.content) for r in results)
