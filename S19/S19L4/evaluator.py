"""The retrieval evaluator of Corrective RAG: a small cross-encoder scores each retrieved chunk against the question,
and the best score decides the action (Yan et al., 2024: Correct / Incorrect / Ambiguous)."""
import os
import tempfile

UPPER, LOWER = 0.5, 0.1        # thresholds: tune them on your own labeled questions


class RetrievalEvaluator:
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

    @staticmethod
    def action(best: float) -> str:
        return "correct" if best >= UPPER else "incorrect" if best < LOWER else "ambiguous"
