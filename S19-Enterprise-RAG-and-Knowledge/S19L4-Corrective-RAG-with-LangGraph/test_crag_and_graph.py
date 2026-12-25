import json

import pytest

from graph_store import QUERIES, LocalGraph
from load_neo4j import statements


@pytest.fixture(scope="module")
def crag():
    try:
        from crag import build_crag
        return build_crag()
    except Exception as e:                                  # FlashRank model download not possible offline
        pytest.skip(f"FlashRank model not available: {e}")


def test_correct_path_uses_the_knowledge_base(crag):
    out = crag.invoke({"question": "How many days of annual leave do I get?"})
    assert out["action"] == "correct" and "24 days" in out["answer"] and "[KB-HR-001#0]" in out["answer"]
    assert not any(t.startswith("web search") for t in out["trace"])


def test_ambiguous_path_adds_the_web(crag):
    out = crag.invoke({"question": "When is the planned maintenance window of the finance portal?"})
    assert out["action"] == "ambiguous" and "first Sunday" in out["answer"] and "paddymaddy.com/support/status" in out["answer"]


def test_incorrect_path_abstains_when_nothing_is_found(crag):
    out = crag.invoke({"question": "What is the capital of Australia?"})
    assert out["action"] == "incorrect" and out["answer"].startswith("I don't know")


def test_graph_multi_hop_on_call():
    assert LocalGraph().on_call_for_policy("KB-FIN-001") == [
        {"policy": "KB-FIN-001", "system": "Finance Portal", "team": "Finance Apps", "on_call": "Maddy"}]


def test_graph_dependents_are_transitive():
    assert [r["affected"] for r in LocalGraph().dependents_of("ServiceNow")] == ["Finance Portal"]
    assert [r["affected"] for r in LocalGraph().dependents_of("PaddyMaddy Connect VPN")] == ["Finance Portal", "HR Portal"]


def test_agent_picks_the_graph_tool():
    from graph_rag import build_agent
    out = build_agent().invoke({"messages": [{"role": "user", "content": "Who is on call for the system where I submit expense claims?"}]})
    assert json.loads(out["messages"][-2].content)["matched_policy"] == "KB-FIN-001"
    assert out["messages"][-1].content.startswith("Maddy is on call")


def test_cypher_is_parameterised():
    assert set(QUERIES) == {"on_call_for_policy", "dependents_of", "policies_owned_by"}
    assert all("$" in q for q in QUERIES.values())
    for q, params in statements():
        assert "'" not in q and '"' not in q            # values travel as parameters, never inside the query text
