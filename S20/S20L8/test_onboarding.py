import asyncio
import json

from langchain_core.messages import AIMessage

import onboarding_tools as ot
from onboarding_agent import build_agent
from run_jobs import main, run_job

JOBS = json.load(open("data/jobs.json"))


def test_all_jobs_verified():
    assert main() == 3


def test_contractor_gets_no_laptop_and_90_days_vpn():
    ot.reset()
    _, calls = run_job(build_agent(), JOBS[2], verbose=False)
    assert "order_laptop" not in calls and json.load(open("workspace/it_state.json"))["vpn"]["taylor.sample"] == 90


def test_nothing_is_emailed_before_approval():
    ot.reset()
    agent, cfg = build_agent(), {"configurable": {"thread_id": "x"}}
    state = agent.invoke({"messages": [{"role": "user", "content": JOBS[0]["request"]}]}, cfg)
    assert state["__interrupt__"][0].value["action_requests"][0]["name"] == "send_email"
    assert list((ot.WS / "outbox").glob("*.json")) == []


def test_rejected_email_is_reported_and_caught_by_the_checker():
    ot.reset()
    state, _ = run_job(build_agent(), JOBS[1], approve=False, verbose=False)
    assert "NOT complete" in state["messages"][-1].content
    assert ot.verify(JOBS[1]["request"]) == ["no welcome email"]


def test_tools_refuse_bad_values():
    ot.reset()
    assert ot.add_to_groups.invoke({"user_name": "x.sample", "groups": ["domain-admins"]}).startswith("Refused")
    assert ot.grant_vpn.invoke({"user_name": "x.sample", "days": 9999}).startswith("Refused")


def test_other_frameworks_build_with_the_same_tools():
    from mcp import Client
    import claude_agent_version as cav
    import openai_agents_version as oav
    assert [t.name for t in oav.TOOLS] == [t.name for t in ot.TOOLS] and oav.TOOLS[6].needs_approval is True

    async def names():
        async with Client(cav.SERVER["instance"]) as c:
            return [t.name for t in (await c.list_tools()).tools]
    assert asyncio.run(names()) == [t.name for t in ot.TOOLS]
    assert asyncio.run(cav.ask_human("mcp__onboarding__grant_vpn", {}, None)).behavior == "allow"
