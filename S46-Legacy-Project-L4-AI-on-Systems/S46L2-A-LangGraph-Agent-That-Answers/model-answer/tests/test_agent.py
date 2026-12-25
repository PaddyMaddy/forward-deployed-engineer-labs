import asyncio

from agent.graph import ask


def run(q):
    return asyncio.run(ask(q))


def test_order_question_reads_three_systems_and_opens_an_incident(monkeypatch):
    monkeypatch.setenv("ALLOW_WRITES", "true")
    s = run("Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?")
    assert [o["tool"] for o in s["observations"]] == ["get_sales_order", "search_incidents", "get_business_partner"]
    assert s["write"]["tool"] == "create_incident" and s["write"]["result"]["number"].startswith("INC")
    assert "delivery block 01" in s["answer"] and "Acme Retail (sample)" in s["answer"]


def test_without_write_permission_the_agent_says_so():
    s = run("Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?")
    assert "writes are disabled" in s["answer"] and s["write"]["status"] == "failed"


def test_is_a_customer_blocked_in_two_phrasings():
    for q in ("Is customer 1000123 blocked?", "Is Acme Retail blocked?"):
        s = run(q)
        assert [o["tool"] for o in s["observations"]] == ["get_business_partner"]
        assert "Acme Retail (sample)" in s["answer"] and "blocked flag not set" in s["answer"]


def test_no_incident_for_a_completed_order():
    s = run("Is there a ticket for order 5002?")
    assert s.get("proposed") is None and "completely processed" in s["answer"]


def test_other_questions_and_refusal():
    assert "ACTIVE until 2027-03-31" in run("Is the scanner SN-ACME-0042 still under warranty?")["answer"]
    assert run("Show the orders for customer 1000456")["answer"] == "orders: 5003 partially processed."
    assert "not something this assistant can do" in run("Delete incident INC0010001")["answer"]
