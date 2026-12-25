"""Agentic RAG with ONE agent: it decides which index to search (or both) and answers."""
from langchain.agents import create_agent
from langchain_core.tools import tool

from fake_llm import get_chat_model
from rag_rules import rag_rules
from retrieval import POLICIES, PRODUCTS, search


@tool
def search_policies(query: str) -> str:
    """Search PaddyMaddy HR, IT, finance and security policies."""
    return search(POLICIES, query)


@tool
def search_products(query: str) -> str:
    """Search PaddyMaddy product sheets (features, pricing, integrations)."""
    return search(PRODUCTS, query)


agent = create_agent(get_chat_model(rag_rules), [search_policies, search_products],
                     system_prompt="Answer from the search results only and cite the [source] ids.")


def ask(question: str) -> dict:
    out = agent.invoke({"messages": [{"role": "user", "content": question}]})
    ai = [m for m in out["messages"] if m.type == "ai"]
    return {"answer": out["messages"][-1].content, "llm_calls": len(ai),
            "tokens": sum(m.usage_metadata["total_tokens"] for m in ai)}
