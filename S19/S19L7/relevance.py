"""Relevance gate: a small cross-encoder scores each retrieved chunk against the question;
below MIN_RELEVANCE the service abstains instead of guessing."""
import os
import tempfile

MIN_RELEVANCE = 0.3            # tune on your own labeled questions: too high = needless "I don't know"


class RelevanceGate:
    def __init__(self, model: str = "ms-marco-TinyBERT-L-2-v2"):
        from flashrank import Ranker
        self.ranker = Ranker(model_name=model, cache_dir=os.getenv("FLASHRANK_CACHE", os.path.join(tempfile.gettempdir(), "flashrank")))

    def scores(self, question: str, texts: list[str]) -> list[float]:
        from flashrank import RerankRequest
        if not texts:
            return []
        res = self.ranker.rerank(RerankRequest(query=question, passages=[{"id": i, "text": t} for i, t in enumerate(texts)]))
        by_id = {r["id"]: float(r["score"]) for r in res}
        return [by_id[i] for i in range(len(texts))]
