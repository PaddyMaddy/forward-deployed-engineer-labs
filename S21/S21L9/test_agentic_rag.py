import json

import multi_agent
import single_agent
from compare import QS, correct


def test_single_agent_picks_both_indexes_for_a_cross_question():
    r = single_agent.ask(QS[-1]["q"])
    assert correct(r["answer"], QS[-1]["expect"]) and r["llm_calls"] == 2


def test_multi_agent_routes_over_a2a_and_composes():
    r = multi_agent.ask(QS[-1]["q"])
    assert r["agents"] == ["product-agent", "policy-agent"] and correct(r["answer"], QS[-1]["expect"])
    assert r["llm_calls"] == 6                                     # route + 2 x (tool call + answer) + compose
    r = multi_agent.ask("What does Ticket Copilot cost per seat?")
    assert r["agents"] == ["product-agent"] and "USD 45" in r["answer"] and r["llm_calls"] == 4


def test_same_accuracy_but_multi_agent_costs_more():
    s = [single_agent.ask(i["q"]) for i in QS]
    m = [multi_agent.ask(i["q"]) for i in QS]
    acc = lambda rs: sum(correct(r["answer"], i["expect"]) for r, i in zip(rs, QS))
    assert acc(s) == acc(m) == 7
    assert sum(r["llm_calls"] for r in m) > 2 * sum(r["llm_calls"] for r in s) - 1


def test_specialists_publish_agent_cards():
    for name, (app, card) in multi_agent.APPS.items():
        assert card.name == name and card.supported_interfaces[0].protocol_version == "1.0"
