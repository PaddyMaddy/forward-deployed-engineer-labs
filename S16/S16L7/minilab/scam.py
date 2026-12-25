"""Scam detection without an LLM: (1) TF-IDF + logistic regression, (2) sentence embeddings + logistic regression,
plus readable red-flag rules that explain a decision to the person who received the message."""
from __future__ import annotations

import re
from functools import lru_cache

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"     # 22M parameters, about 90 MB, CPU friendly
COMPANY_DOMAINS = ("paddymaddy.com",)

FLAGS = [
    ("asks for a code, password, PIN or bank details", re.compile(r"\b(code|password|pin|bank (details|login)|card numbers?|date of birth)\b", re.I)),
    ("pressure to act fast", re.compile(r"\b(urgent|immediately|within 24 hours|before (midnight|5 pm)|final notice|now!*)\b", re.I)),
    ("money, gift cards or fees", re.compile(r"\b(gift (cards?|voucher)|fee|wire transfer|refund of|bonus|won)\b", re.I)),
    ("threat of losing access", re.compile(r"\b(suspended|closed|revoked|lose access|will stop)\b", re.I)),
    ("secrecy or a side channel", re.compile(r"\b(confidential|whatsapp|personal (number|phone)|keep it (quiet|confidential))\b", re.I)),
]
URL = re.compile(r"https?://([^/\s]+)", re.I)


def red_flags(text: str) -> list[str]:
    found = [name for name, rx in FLAGS if rx.search(text)]
    for host in URL.findall(text):
        if not host.lower().endswith(COMPANY_DOMAINS):
            found.append(f"link to an outside domain ({host})")
    return found


def tfidf_model():
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2), LogisticRegression(max_iter=2000, C=4))


@lru_cache(maxsize=1)
def encoder():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBED_MODEL, device="cpu")


def embed(texts: list[str]) -> np.ndarray:
    return encoder().encode(texts, batch_size=64, normalize_embeddings=True, show_progress_bar=False)


class EmbeddingClassifier:
    """Meaning-based: similar messages get similar vectors even when the words differ."""

    def fit(self, texts, labels):
        self.clf = LogisticRegression(max_iter=2000, C=4).fit(embed(list(texts)), labels)
        return self

    def predict(self, texts):
        return self.clf.predict(embed(list(texts)))

    def predict_proba(self, texts):
        return self.clf.predict_proba(embed(list(texts)))
