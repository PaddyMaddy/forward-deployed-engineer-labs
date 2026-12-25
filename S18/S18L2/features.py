"""From text to numbers: bag of words vs TF-IDF, the words that define each queue, ticket similarity, and whether
spaCy normalisation helps a classic classifier (measured, not assumed)."""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline

from preprocess import nlp

HERE = Path(__file__).parent


def load():
    with (HERE / "data" / "tickets.csv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return [r["text"] for r in rows], [r["queue"] for r in rows]


def lemmatised(texts: list[str]) -> list[str]:
    return [" ".join(t.lemma_.lower() for t in doc if not (t.is_stop or t.is_punct)) for doc in nlp().pipe(texts, batch_size=256)]


def main() -> dict:
    texts, labels = load()
    bow = CountVectorizer().fit(texts)
    tfidf = TfidfVectorizer(sublinear_tf=True, stop_words="english").fit(texts)     # stop words removed for reading
    print(f"{len(texts)} tickets; vocabulary {len(bow.vocabulary_)} words; bag of words row for ticket 1: {int(bow.transform(texts[:1]).sum())} counts")
    x = tfidf.transform(texts)
    vocab = np.array(tfidf.get_feature_names_out())
    for q in sorted(set(labels)):
        rows = x[[i for i, l in enumerate(labels) if l == q]]
        top = vocab[np.asarray(rows.mean(0)).ravel().argsort()[::-1][:5]]
        print(f"  top TF-IDF words for {q:<9} {list(top)}")
    sims = cosine_similarity(x[:1], x).ravel()
    best = sims.argsort()[::-1][1]
    print(f"most similar to {texts[0]!r}:\n  {texts[best]!r} (cosine {sims[best]:.2f})")
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    model = lambda: make_pipeline(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True), LogisticRegression(max_iter=2000))
    raw = cross_val_score(model(), texts, labels, cv=cv).mean()
    lem = cross_val_score(model(), lemmatised(texts), labels, cv=cv).mean()
    print(f"5-fold accuracy: raw text {raw:.3f}  vs  spaCy lemmas without stop words {lem:.3f}")
    return {"raw": raw, "lemmatised": lem, "vocab": len(bow.vocabulary_)}


if __name__ == "__main__":
    main()
