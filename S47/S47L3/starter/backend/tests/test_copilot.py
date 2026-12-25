from fastapi.testclient import TestClient

from app.answer import Answerer, ExtractiveFakeLLM
from app.embeddings import HashingEmbedder
from app.ingest import load_folder
from app.main import DATA, create_app
from app.models import Principal
from app.retrieval import hybrid_search
from app.store import InMemoryStore

PADDY = Principal(user="paddy", tenant="paddymaddy", groups=["all-staff"])
MADDY_HR = Principal(user="maddy", tenant="paddymaddy", groups=["all-staff", "hr"])
NW = Principal(user="nw.user", tenant="northwind-sample", groups=["all-staff"])


def make():
    emb = HashingEmbedder()
    s = InMemoryStore(emb)
    s.upsert(load_folder(DATA))
    return s, emb, Answerer(ExtractiveFakeLLM())


def ask(p, q):
    s, emb, ans = make()
    return ans.answer(q, hybrid_search(s, emb, p, q))


def test_ingest_reads_acl_front_matter():
    chunks = load_folder(DATA)
    assert len({c.doc_id for c in chunks}) == 6
    hr = [c for c in chunks if c.doc_id == "POL-HR-004"]
    assert hr and all(c.groups == ["hr"] and c.classification == "confidential" for c in hr)


def test_answer_has_valid_citations():
    a = ask(PADDY, "What is the hotel limit per night in metro cities?")
    assert not a.abstained and "USD 250" in a.answer
    assert a.citations and a.citations[0].doc_id == "POL-TRV-001"


def test_paraphrase_found_by_vector_search():
    a = ask(PADDY, "How much can I spend on lodging each night?")
    assert not a.abstained and a.citations[0].doc_id == "POL-TRV-001"


def test_exact_id_found_by_keyword_search():
    s, emb, _ = make()
    hits = hybrid_search(s, emb, PADDY, "POL-SEC-003")
    assert {h.chunk.doc_id for h in hits} == {"POL-SEC-003"} and all(h.keyword_rank for h in hits)


def test_acl_blocks_confidential_document():
    s, emb, _ = make()
    for h in hybrid_search(s, emb, PADDY, "What are the compensation bands for L4 engineers?", k=10):
        assert h.chunk.doc_id != "POL-HR-004"
    assert ask(PADDY, "What are the compensation bands for L4 engineers?").abstained
    a = ask(MADDY_HR, "What are the compensation bands for L4 engineers?")
    assert not a.abstained and "185,000" in a.answer


def test_tenant_isolation():
    a = ask(NW, "What is the hotel limit per night?")
    assert "USD 180" in a.answer and all(c.doc_id.startswith("NW-") for c in a.citations)


def test_abstains_when_not_in_documents():
    a = ask(PADDY, "What is the parental leave policy for employees on Mars?")
    assert a.abstained and a.citations == []


def test_api_end_to_end():
    with TestClient(create_app(auth_mode="dev")) as c:
        h = {"X-User": "paddy", "X-Tenant": "paddymaddy", "X-Groups": "all-staff"}
        r = c.post("/ask", json={"question": "Within how many days must I submit an expense claim?"}, headers=h)
        assert r.status_code == 200 and "30 days" in r.json()["answer"]
        assert [d["doc_id"] for d in c.get("/documents", headers=h).json()] == ["POL-EXP-002", "POL-SEC-003", "POL-TRV-001"]
        assert c.post("/ingest", headers=h).status_code == 403
