from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import api
from doc_assistant import DocAssistant


@pytest.fixture(scope="module")
def client():
    api.assistant = DocAssistant()
    c = TestClient(api.app)
    for p in sorted(Path("data/images").glob("*.png")) + [Path("data/audio/support_call.wav")]:
        assert c.post("/documents", files={"file": (p.name, p.read_bytes())}).status_code == 200
    return c


def ask(c, q):
    return c.post("/ask", json={"question": q}).json()


def test_types_and_review_queue(client):
    docs = api.assistant.docs
    assert docs["invoice_pm-inv-2041.png"]["status"] == "auto-approved" and docs["invoice_pm-inv-2041_scan.png"]["status"] == "needs review"
    assert docs["support_call.wav"]["type"] == "recording" and len(docs["support_call.wav"]["segments"]) == 3
    assert {r["doc_id"] for r in client.get("/review").json()} == {"invoice_pm-inv-2041_scan.png"}


def test_answers_cite_a_box_or_a_time(client):
    r = ask(client, "What does the docking station cost per unit?")
    assert "260.00" in r["answer"] and r["citations"][0]["doc_id"].startswith("invoice_pm-inv-2041")
    r = ask(client, "Which error did the caller report on the call?")
    assert any(c["modality"] == "audio" and c["locator"] == "0.6-3.4 s" for c in r["citations"])
    assert "Summit Parts (sample)" in ask(client, "Who is the shipping label for order SO-1006 addressed to?")["answer"]


def test_abstains_and_rejects_bad_uploads(client):
    assert ask(client, "What is our parental leave policy?")["citations"] == []
    assert client.post("/documents", files={"file": ("x.exe", b"MZ")}).status_code == 415
