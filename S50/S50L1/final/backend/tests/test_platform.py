from app.workflows import process_once


def start(c):
    return c.post("/conversations", json={"customer_email": "paddy@paddymaddy.com"}).json()["id"]


def test_rag_answer_with_citation(env):
    c, _, _ = env
    cid = start(c)
    a = c.post(f"/conversations/{cid}/messages", json={"text": "How long do refunds take?"}).json()
    assert "5 to 7 business days" in a["text"] and a["citations"][0]["doc"] == "returns-refunds"


def test_not_in_help_center(env):
    c, _, _ = env
    a = c.post(f"/conversations/{start(c)}/messages", json={"text": "Do you sell spaceships?"}).json()
    assert a["found"] is False


def test_refund_workflow_small_amount_auto_approved(env):
    c, engine, r = env
    cid = start(c)
    a = c.post(f"/conversations/{cid}/messages", json={"text": "I want a refund for PM-ORD-1001"}).json()
    assert a["workflow"] == "refund" and r.xlen("support:workflows") == 1
    assert process_once(r, engine) == 1
    last = c.get(f"/conversations/{cid}").json()["messages"][-1]
    assert last["text"].startswith("Refund of $49 for PM-ORD-1001 approved") and last["meta"] == {"workflow": "refund"}
    assert r.xpending("support:workflows", "automation")["pending"] == 0


def test_large_refund_goes_to_an_agent(env):
    c, engine, r = env
    cid = start(c)
    c.post(f"/conversations/{cid}/messages", json={"text": "Please refund PM-ORD-1002"})
    process_once(r, engine)
    conv = c.get(f"/conversations/{cid}").json()
    assert conv["status"] == "handoff" and "needs a quick check" in conv["messages"][-1]["text"]


def test_someone_elses_order_is_not_found(env):
    c, engine, r = env
    cid = start(c)
    c.post(f"/conversations/{cid}/messages", json={"text": "change the address for PM-ORD-1003"})
    process_once(r, engine)
    assert "couldn't find order PM-ORD-1003" in c.get(f"/conversations/{cid}").json()["messages"][-1]["text"]
