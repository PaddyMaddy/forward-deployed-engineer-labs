import specialists
from single_agent import agent as single
from supervisor import CALLS, build, final_reports

REQ = ("Paddy is moving to the Denver office next week: update the shipping address for his laptop, "
       "and how many leave days can he carry over?")


def setup_function():
    specialists.STATE["shipping"]["paddy"] = "Austin office"


def test_supervisor_hands_off_to_two_specialists_and_finishes():
    CALLS["llm"] = 0
    state = build().invoke({"request": REQ})
    reps = final_reports(state)
    assert [r["agent"] for r in reps] == ["it_agent", "hr_agent"]
    assert "Denver office" in reps[0]["result"] and "10 days move to next year" in reps[1]["result"]
    assert "this is about Paddy" in reps[1]["task"]                  # the handoff carried its context
    assert CALLS["llm"] == 7


def test_specialists_only_have_their_own_tools():
    tools = lambda a: sorted(a.get_graph().nodes["tools"].data.tools_by_name)
    assert tools(specialists.IT) == ["update_shipping_address"] and tools(specialists.HR) == ["leave_balance"]


def test_single_agent_needs_fewer_calls_for_this_request():
    out = single.invoke({"messages": [{"role": "user", "content": REQ}]})
    assert sum(1 for m in out["messages"] if m.type == "ai") == 2
    assert "Denver office" in out["messages"][-1].content and "10 days" in out["messages"][-1].content


def test_one_specialist_request():
    state = build().invoke({"request": "What budget is left in the IT cost center?"})
    assert [r["agent"] for r in final_reports(state)] == ["finance_agent"] and "182,000" in state["answer"]
