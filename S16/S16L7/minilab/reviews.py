"""Review insights: which parts of the product people praise or complain about, with numbers and quotes.

Local and free: spaCy splits sentences and finds lemmas and noun phrases; aspect words (with an embedding fallback) map
each sentence to a product aspect; a tone classifier on top of embeddings (36 seed sentences + weak labels taken from this
product's own star ratings) marks it as praise or complaint, and is measured on 14 hand-labelled sentences. An LLM then only writes the summary from these numbers (fewer tokens, fewer
invented facts)."""
from __future__ import annotations

import json
from collections import defaultdict
from functools import lru_cache

import numpy as np

from .data import read
from .scam import embed

ASPECTS = {    # aspect -> words that name it (matched on spaCy lemmas); embeddings decide when no word matches
    "search": ["search", "find", "filter", "searching"], "mobile app": ["mobile", "app", "android", "iphone", "phone"],
    "notifications": ["notification", "alert", "digest", "push"], "dashboard": ["dashboard", "chart", "report", "sla"],
    "price": ["price", "pricing", "cost", "value", "expensive", "cheap"], "support": ["support", "onboarding", "helpdesk"],
    "integrations": ["integration", "sync", "jira", "slack", "servicenow", "crm"],
}
# 18 + 18 hand-labelled sentences about OTHER products: enough to train a tone classifier on top of embeddings.
SEED_POSITIVE = ["The checkout flow is fast and simple", "Their team solved my issue the same day", "Great value for the money",
                 "Reports are clear and easy to share", "Setup took five minutes", "Works perfectly on my tablet",
                 "Alerts reach me right away", "Love the new design", "The export feature saves me hours", "Reliable and quick every day",
                 "Customer service was friendly and helpful", "Finding old orders is instant", "The weekly summary email is useful",
                 "Their agent fixed it within an hour", "The calendar integration works well", "Our managers like the overview page",
                 "Fair price for what you get", "The search box finds things instantly"]
SEED_NEGATIVE = ["The app freezes every time I upload a file", "Nobody answered my emails for a week", "Way too expensive for what it does",
                 "Pages take forever to load", "I keep getting logged out", "The sync makes duplicate records",
                 "I get spammed with alerts all day", "The update broke the export", "It is missing basic features",
                 "Prices doubled without warning", "Results never show the item I need", "Messages arrive hours too late",
                 "The graphs cannot be downloaded", "Support closed my case without solving it", "There is no connector for our ERP",
                 "The overview page is very slow", "Search returns nothing for exact names", "Charging per user is too costly for a small shop"]


@lru_cache(maxsize=1)
def nlp():
    import spacy
    return spacy.load("en_core_web_sm", disable=["ner"])


def tone_model(rows: list[dict]):
    """Praise (1) / complaint (0) classifier on sentence embeddings, trained on
    (a) the 36 seed sentences about other products and
    (b) weak labels from THIS product: one-sentence reviews with 1-2 stars (complaint) or 4-5 stars (praise)."""
    from sklearn.linear_model import LogisticRegression
    weak = [(r["text"].strip(), int(int(r["stars"]) >= 4)) for r in rows
            if int(r["stars"]) != 3 and len(list(nlp()(r["text"]).sents)) == 1]
    texts = SEED_POSITIVE + SEED_NEGATIVE + [t for t, _ in weak]
    labels = [1] * len(SEED_POSITIVE) + [0] * len(SEED_NEGATIVE) + [y for _, y in weak]
    return LogisticRegression(C=10, max_iter=1000).fit(embed(texts), labels), len(weak)


def aspect_of(sent, vec, a_vecs) -> str:
    lemmas = {t.lemma_.lower() for t in sent} | {t.text.lower() for t in sent}
    hits = [a for a, words in ASPECTS.items() if lemmas & set(words)]
    if len(hits) == 1:
        return hits[0]
    names = hits or list(ASPECTS)
    sims = {a: float(vec @ a_vecs[a]) for a in names}
    return max(sims, key=sims.get)


def analyse(rows: list[dict] | None = None) -> dict:
    rows = rows or read("reviews.csv")
    sents, meta = [], []
    for r in rows:
        doc = nlp()(r["text"])
        for s in doc.sents:
            if len(s.text.strip()) > 3:
                sents.append(s)
                meta.append((r["review_id"], int(r["stars"])))
    e = embed([s.text.strip() for s in sents])
    a_vecs = dict(zip(ASPECTS, embed([f"{a}: {', '.join(w)}" for a, w in ASPECTS.items()])))
    tone, n_weak = tone_model(rows)
    praise = tone.predict(e)
    by = defaultdict(lambda: {"mentions": 0, "complaints": 0, "stars": [], "quotes_neg": [], "quotes_pos": [], "phrases": defaultdict(int)})
    for s, vec, (rid, stars), good in zip(sents, e, meta, praise):
        b = by[aspect_of(s, vec, a_vecs)]
        b["mentions"] += 1
        b["stars"].append(stars)
        b["complaints"] += int(not good)
        (b["quotes_pos"] if good else b["quotes_neg"]).append(s.text.strip())
        for c in s.noun_chunks:
            b["phrases"][c.text.lower()] += 1
    out = []
    for name, b in by.items():
        out.append({"aspect": name, "mentions": b["mentions"], "complaint_share": round(b["complaints"] / b["mentions"], 2),
                    "avg_stars": round(float(np.mean(b["stars"])), 2),
                    "top_complaint": max(set(b["quotes_neg"]), key=b["quotes_neg"].count) if b["quotes_neg"] else None,
                    "top_praise": max(set(b["quotes_pos"]), key=b["quotes_pos"].count) if b["quotes_pos"] else None,
                    "phrases": [p for p, _ in sorted(b["phrases"].items(), key=lambda kv: -kv[1])[:3]]})
    out.sort(key=lambda x: -x["mentions"] * x["complaint_share"])          # biggest problems first
    check = read("tone_check.csv")                    # 14 sentences a person labeled: measure before trusting
    acc = float(np.mean(tone.predict(embed([c["sentence"] for c in check])) == np.array([c["tone"] == "praise" for c in check])))
    return {"reviews": len(rows), "sentences": len(sents), "avg_stars": round(float(np.mean([int(r["stars"]) for r in rows])), 2),
            "tone_training": {"seed": len(SEED_POSITIVE) + len(SEED_NEGATIVE), "weak_from_stars": n_weak, "check_accuracy": round(acc, 2)},
            "aspects": out}


SUMMARY_SYSTEM = ("You are a product analyst. Using ONLY the JSON facts given, write: 1) a 2-sentence summary, 2) the top 3 problems "
                  "with numbers, 3) one recommended action per problem. Do not invent numbers or features.")


def summary_prompt(insights: dict) -> str:
    slim = {**insights, "aspects": [{k: v for k, v in a.items() if k != "phrases"} for a in insights["aspects"]]}
    return "<facts>\n" + json.dumps(slim, indent=1) + "\n</facts>"


def local_summary(insights: dict) -> str:
    """No-LLM fallback: the same facts as template sentences (always available, adds nothing the facts do not say)."""
    worst = sorted(insights["aspects"], key=lambda a: -a["mentions"] * a["complaint_share"])[:3]
    best = max(insights["aspects"], key=lambda a: (1 - a["complaint_share"]) * a["mentions"])
    lines = [f"{insights['reviews']} reviews, average {insights['avg_stars']} stars. Most praised: {best['aspect']} ({best['top_praise']})."]
    for i, a in enumerate(worst, 1):
        lines.append(f"{i}. {a['aspect']}: {a['mentions']} mentions, {int(a['complaint_share'] * 100)}% complaints, avg {a['avg_stars']} stars - \"{a['top_complaint']}\"")
    return "\n".join(lines)
