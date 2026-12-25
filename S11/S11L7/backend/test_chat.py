import json

from fastapi.testclient import TestClient

from backend import chat

chat.DELAY = 0
c = TestClient(chat.app)


def events(question):
    out = []
    with c.stream("POST", "/api/chat", json={"question": question}) as r:
        assert r.headers["content-type"].startswith("text/event-stream")
        for block in r.read().decode().strip().split("\n\n"):
            ev, data = block.split("\n", 1)
            out.append((ev.removeprefix("event: "), json.loads(data.removeprefix("data: "))))
    return out


def test_answer_streams_tokens_with_citations_that_match_sources():
    ev = events("My VPN drops every few minutes at home on Wi-Fi. How do I fix it?")
    assert ev[0][0] == "sources" and [s["id"] for s in ev[0][1]] == ["KB0010001", "KB0010005"]
    text = "".join(d["text"] for e, d in ev if e == "token")
    assert "remove the PaddyMaddy profile" in text and "[1]" in text and "[2]" in text
    assert ev[-1] == ("done", {"citations": [1, 2]})
    assert sum(1 for e, _ in ev if e == "token") > 20             # really streamed, not one blob


def test_unknown_question_has_no_sources_and_no_citations():
    ev = events("What is the cafeteria menu today?")
    assert ev[0] == ("sources", []) and ev[-1] == ("done", {"citations": []})


def test_error_event():
    assert events("simulate error please")[-1] == ("error", {"message": "The model provider timed out. Please try again."})


def test_validation():
    assert c.post("/api/chat", json={"question": "x"}).status_code == 422
