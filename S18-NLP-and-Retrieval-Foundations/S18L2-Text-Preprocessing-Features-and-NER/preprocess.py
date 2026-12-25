"""Text preprocessing with spaCy: sentences, tokens, lemmas, part of speech, stop words, noun chunks, and a normalised
form for classic models. (Modern embedding models and LLMs take raw text: normalise only when a model needs it.)"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import spacy

HERE = Path(__file__).parent


@lru_cache(maxsize=1)
def nlp():
    return spacy.load("en_core_web_sm")


def normalise(text: str) -> str:
    """Lowercase lemmas, without stop words, punctuation, spaces and numbers-only tokens."""
    return " ".join(t.lemma_.lower() for t in nlp()(text) if not (t.is_stop or t.is_punct or t.is_space or t.like_num))


def main() -> None:
    text = (HERE / "data" / "texts.txt").read_text(encoding="utf-8").splitlines()[0]
    doc = nlp()(text)
    print(f"pipeline: {nlp().pipe_names}")
    print(f"sentences: {[s.text for s in doc.sents]}")
    print(f"{'token':<12} {'lemma':<10} {'pos':<6} {'stop':<5}")
    for t in list(doc)[:12]:
        print(f"{t.text:<12} {t.lemma_:<10} {t.pos_:<6} {str(t.is_stop):<5}")
    print("noun chunks:", [c.text for c in doc.noun_chunks])
    print("normalised: ", normalise(text))


if __name__ == "__main__":
    main()
