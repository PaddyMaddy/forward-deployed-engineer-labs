import json


def start(c):
    return c.post("/conversations", json={"customer_email": "paddy@paddymaddy.com"}).json()["id"]


def events(resp_text: str) -> list[tuple[str, object]]:
    out = []
    for block in resp_text.strip().split("\n\n"):
        ev = dict(line.split(": ", 1) for line in block.splitlines())
        out.append((ev["event"], json.loads(ev["data"])))
    return out


def test_answer_streams_token_by_token(env):
    c, _, _ = env
    with c.stream("POST", f"/conversations/{start(c)}/stream", json={"text": "How long do refunds take?"}) as r:
        assert r.headers["content-type"].startswith("text/event-stream")
        evs = events(r.read().decode())
    tokens = [d for e, d in evs if e == "token"]
    assert len(tokens) > 10 and "".join(tokens).startswith("Refunds go back to the original payment method")
    assert evs[-1][0] == "done" and evs[-1][1]["citations"][0]["doc"] == "returns-refunds"


def test_two_misses_hand_off_and_agent_takes_over(env):
    c, _, r = env
    cid = start(c)
    c.post(f"/conversations/{cid}/messages", json={"text": "When will my order arrive?"})
    out = c.post(f"/conversations/{cid}/messages", json={"text": "Where is it right now?"}).json()
    assert out["handoff"] == "bot could not answer twice"
    q = c.get("/agent/queue").json()
    assert [(x["conversation_id"], x["reason"]) for x in q] == [(str(cid), "bot could not answer twice")]
    assert c.post(f"/conversations/{cid}/messages", json={"text": "hello?"}).json() == {"text": "", "silent": True}
    agent = "maddy@paddymaddy.com"
    assert c.post(f"/agent/conversations/{cid}/claim", json={"agent": agent}).json()["status"] == "agent"
    c.post(f"/agent/conversations/{cid}/reply", json={"agent": agent, "text": "Hi Paddy, your parcel is out for delivery today."})
    msgs = c.get(f"/conversations/{cid}").json()["messages"]
    assert [m["role"] for m in msgs[-3:]] == ["customer", "system", "agent"] and c.get("/agent/queue").json() == []


def test_upset_customer_gets_high_priority(env):
    c, _, _ = env
    cid = start(c)
    out = c.post(f"/conversations/{cid}/messages", json={"text": "This is the worst service, I am angry"}).json()
    assert out["handoff"] == "customer is upset" and c.get("/agent/queue").json()[0]["priority"] == "high"


def test_cannot_reply_without_claiming(env):
    c, _, _ = env
    cid = start(c)
    c.post(f"/conversations/{cid}/messages", json={"text": "I want to talk to a human"})
    assert c.post(f"/agent/conversations/{cid}/reply", json={"agent": "maddy@paddymaddy.com", "text": "hi"}).status_code == 409
