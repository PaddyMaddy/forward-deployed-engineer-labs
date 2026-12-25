"""The same comparison with Microsoft Agent Framework (the successor to AutoGen and Semantic Kernel agents).
Needs OPENAI_API_KEY (pip install agent-framework-core agent-framework-openai).
Single agent: one Agent with both search tools. Multi-agent: two specialist Agents used as tools by an orchestrator
(agent.as_tool()); to run a specialist on another server, wrap it with A2AAgent(url=...) instead."""
import asyncio

from agent_framework import tool
from agent_framework.openai import OpenAIChatClient

from retrieval import POLICIES, PRODUCTS, search


@tool(description="Search PaddyMaddy HR, IT, finance and security policies.")
def search_policies(query: str) -> str:
    return search(POLICIES, query)


@tool(description="Search PaddyMaddy product sheets (features, pricing, integrations).")
def search_products(query: str) -> str:
    return search(PRODUCTS, query)


client = OpenAIChatClient(model="gpt-6-luna")
CITE = "Answer only from the search results and cite the [source] ids."

single = client.as_agent(name="assistant", instructions=CITE, tools=[search_policies, search_products])

policy_agent = client.as_agent(name="policy_agent", description="Answers policy questions", instructions=CITE, tools=[search_policies])
product_agent = client.as_agent(name="product_agent", description="Answers product questions", instructions=CITE, tools=[search_products])
orchestrator = client.as_agent(name="orchestrator", instructions="Ask the right specialist(s), then combine their answers with the source ids.",
                               tools=[policy_agent.as_tool(), product_agent.as_tool()])


async def main():
    q = "Can a contractor use PaddyMaddy Connect, and for how long is their access valid?"
    print("single:", (await single.run(q)).text)
    print("multi :", (await orchestrator.run(q)).text)


if __name__ == "__main__":
    asyncio.run(main())
