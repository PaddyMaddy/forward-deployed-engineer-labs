"""Train the ticket-queue classifier (TF-IDF + logistic regression) and save it for the API image.

  python app/train.py data/tickets.csv model
Writes model/model.joblib and model/metrics.json. Runs at image build time (Dockerfile stage "train").
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import joblib
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline, make_union

MODEL_VERSION = "1.0.0"


def load(path: Path) -> tuple[list[str], list[str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return [r["text"] for r in rows], [r["queue"] for r in rows]


def build():
    """Word 1-2 grams plus character 2-5 grams: robust to typos and short tickets."""
    features = make_union(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
                          TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True))
    return make_pipeline(features, LogisticRegression(max_iter=3000, C=20))


def train(csv_path: Path, out_dir: Path) -> dict:
    texts, labels = load(csv_path)
    # Small data: 5-fold cross-validation gives a steadier estimate than a single 25 % hold-out split.
    cv = cross_validate(build(), texts, labels, cv=StratifiedKFold(5, shuffle=True, random_state=42),
                        scoring=("accuracy", "f1_macro"))
    metrics = {"model_version": MODEL_VERSION, "sklearn": sklearn.__version__, "n_examples": len(texts),
               "accuracy": round(float(cv["test_accuracy"].mean()), 3), "macro_f1": round(float(cv["test_f1_macro"].mean()), 3),
               "evaluation": "5-fold stratified cross-validation", "labels": sorted(set(labels))}
    final = build().fit(texts, labels)          # ship a model trained on every example
    out_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(final, out_dir / "model.joblib")
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return metrics


if __name__ == "__main__":
    src, out = (Path(a) for a in (sys.argv[1:3] if len(sys.argv) > 2 else ("data/tickets.csv", "model")))
    m = train(src, out)
    print(f"trained {m['labels']} on {m['n_examples']} tickets; cross-validated accuracy {m['accuracy']}, macro F1 {m['macro_f1']}")
    print(f"saved {out / 'model.joblib'}")
