"""Resume-to-job semantic search: rank candidates for each job by meaning (sentence embeddings) and by skills
(spaCy PhraseMatcher), and explain every score with matched and missing skills. Sample data only."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import spacy
from spacy.matcher import PhraseMatcher

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
W_SEMANTIC, W_SKILLS = 0.6, 0.4


@lru_cache(maxsize=1)
def matcher():
    nlp = spacy.load("en_core_web_sm", disable=["ner", "parser"])
    m = PhraseMatcher(nlp.vocab, attr="LOWER")
    skills = [s.strip() for s in (DATA / "skills.txt").read_text(encoding="utf-8").splitlines() if s.strip()]
    m.add("SKILL", [nlp.make_doc(s) for s in skills])
    return nlp, m


ALIASES = {"rag": ["retrieval"], "llm": ["llms", "chatbot"], "vector database": ["pgvector", "chroma"], "rest api": ["rest apis"]}   # plurals and synonyms phrase matching misses


def skills_in(text: str) -> set[str]:
    nlp, m = matcher()
    doc = nlp(text)
    found = {doc[s:e].text.lower() for _, s, e in m(doc)}
    low = text.lower()
    found |= {k for k, words in ALIASES.items() if any(w in low for w in words)}
    return found


def rank(job_text: str, resumes: dict[str, str]) -> list[dict]:
    from minirag.pipeline import embed
    names = list(resumes)
    sims = embed([resumes[n] for n in names]) @ embed([job_text])[0]
    need = skills_in(job_text)
    rows = []
    for n, s in zip(names, sims):
        have = skills_in(resumes[n])
        cover = len(need & have) / len(need) if need else 0.0
        rows.append({"candidate": n.removesuffix(".txt"), "score": round(W_SEMANTIC * float(s) + W_SKILLS * cover, 3), "semantic": round(float(s), 3),
                     "skill_cover": round(cover, 2), "matched": sorted(need & have), "missing": sorted(need - have)})
    return sorted(rows, key=lambda r: -r["score"])


def load(folder: str) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8").strip() for p in sorted((DATA / folder).glob("*.txt"))}


def main() -> dict:
    resumes, jobs = load("resumes"), load("jobs")
    out = {}
    for j, text in jobs.items():
        out[j] = rank(text, resumes)
        print(f"\n{text.split('.')[0]}")
        for r in out[j][:3]:
            print(f"  {r['candidate']}  score {r['score']:.3f} (meaning {r['semantic']:.2f}, skills {r['skill_cover']:.0%})  matched {r['matched']}  missing {r['missing'][:4]}")
    return out


if __name__ == "__main__":
    main()
