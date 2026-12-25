"""The same team in CrewAI: two specialist agents and a manager (Process.hierarchical) that delegates the tasks.
Needs an LLM key (OPENAI_API_KEY here) and CrewAI in its OWN virtual environment: crewai 1.15 pins mcp<2 and
pydantic<2.13, which conflicts with the MCP 2.x SDK used elsewhere in this section.
python -m venv .venv-crew && .venv-crew/bin/pip install crewai && .venv-crew/bin/python crew.py"""
import json

from crewai import LLM, Agent, Crew, Process, Task
from crewai.tools import tool

STATE = {"shipping": {"paddy": "Austin office"}, "leave_balance": {"paddy": 13}}


@tool("Update shipping address")
def update_shipping_address(user: str, office: str) -> str:
    """Change the office where a user's IT equipment is shipped."""
    old = STATE["shipping"].get(user)
    STATE["shipping"][user] = office
    return f"shipping address of {user}: {old} -> {office}"


@tool("Leave balance")
def leave_balance(user: str) -> str:
    """Unused annual leave days of a user this year (up to 10 carry over)."""
    return json.dumps({"user": user, "unused_days": STATE["leave_balance"][user], "carry_over_max": 10})


llm = LLM(model="openai/gpt-6-luna", temperature=0)

it_agent = Agent(role="IT specialist", goal="Keep staff equipment and shipping details correct",
                 backstory="You run PaddyMaddy's IT service desk.", tools=[update_shipping_address], llm=llm, allow_delegation=False)
hr_agent = Agent(role="HR specialist", goal="Answer leave questions from the HR system",
                 backstory="You are PaddyMaddy's HR partner.", tools=[leave_balance], llm=llm, allow_delegation=False)

handle_move = Task(description="Paddy (user id 'paddy') moves to the Denver office next week. Update the shipping address of his laptop "
                               "and tell him how many leave days he can carry over.",
                   expected_output="One short paragraph that confirms the new shipping office and states the carry-over days.")

crew = Crew(agents=[it_agent, hr_agent], tasks=[handle_move], process=Process.hierarchical, manager_llm=llm, verbose=True)

if __name__ == "__main__":
    result = crew.kickoff()
    print(result.raw)
    print("token usage:", result.token_usage)
