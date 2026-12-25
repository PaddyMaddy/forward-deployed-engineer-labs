import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from matcher.match import main as match_main, skills_in  # noqa: E402
from minirag.__main__ import evaluate  # noqa: E402
from minirag.pipeline import Index, ask, chunk, supported  # noqa: E402


def test_chunks_carry_source_and_section():
    cs = chunk()
    assert len({c.metadata["source"] for c in cs}) == 13
    assert any(c.metadata.get("section") == "Passwords" for c in cs)


def test_rag_answers_with_citations_and_evaluates(tmp_path):
    idx = Index(chunk(), path=tmp_path / "db")
    out = ask(idx, "How long must a password be?")
    assert "14 characters" in out["answer"] and out["cited"][0].startswith("it_policy.md") and out["supported"] == 1.0
    s = evaluate(idx)
    assert s["hit@3"] >= 0.9 and s["citation_ok"] >= 0.8


def test_unsupported_answer_scores_low(tmp_path):
    idx = Index(chunk(), path=tmp_path / "db2")
    chunks = idx.retrieve("How long must a password be?")
    assert supported("Passwords need 6 characters and expire weekly in the Chicago office.", chunks) < 1.0


def test_skills_and_ranking():
    assert {"python", "rag", "vector database"} <= skills_in("Built a retrieval app in Python with pgvector")
    out = match_main()
    assert out["fde_genai.txt"][0]["candidate"] in ("candidate_01", "candidate_05")
    assert out["servicenow_ai.txt"][0]["candidate"] == "candidate_04"
    assert out["platform_engineer.txt"][0]["candidate"] in ("candidate_06", "candidate_03")
