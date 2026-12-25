"""Logistic regression: predict churn, then read accuracy, precision, recall, F1, ROC AUC and pick a threshold."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, classification_report, confusion_matrix,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HERE = Path(__file__).parent
NUMERIC = ["tenure_months", "monthly_spend", "tickets_90d", "nps"]
CATEGORICAL = ["plan"]


def load():
    df = pd.read_csv(HERE / "data" / "customer_churn.csv")
    return df[NUMERIC + CATEGORICAL], df["churned"]


def model():
    prep = ColumnTransformer([("num", StandardScaler(), NUMERIC), ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)])
    return make_pipeline(prep, LogisticRegression(max_iter=1000))


def threshold_table(y_true, proba, thresholds=(0.5, 0.4, 0.3, 0.2)) -> pd.DataFrame:
    rows = []
    for t in thresholds:
        pred = (proba >= t).astype(int)
        rows.append({"threshold": t, "precision": precision_score(y_true, pred, zero_division=0),
                     "recall": recall_score(y_true, pred), "flagged": int(pred.sum())})
    return pd.DataFrame(rows)


def main() -> dict:
    x, y = load()
    print(f"churn rate: {y.mean():.1%} of {len(y)} sample customers")
    x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=0.25, stratify=y, random_state=42)
    base = DummyClassifier(strategy="most_frequent").fit(x_tr, y_tr)
    print(f"baseline 'nobody churns': accuracy {accuracy_score(y_te, base.predict(x_te)):.3f}, recall 0.000  <- accuracy alone misleads")
    clf = model().fit(x_tr, y_tr)
    proba = clf.predict_proba(x_te)[:, 1]
    pred = (proba >= 0.5).astype(int)
    print("confusion matrix [[TN FP] [FN TP]]:", confusion_matrix(y_te, pred).tolist())
    print(classification_report(y_te, pred, target_names=["stayed", "churned"], digits=3))
    auc, ap = roc_auc_score(y_te, proba), average_precision_score(y_te, proba)
    print(f"ROC AUC {auc:.3f}   PR AUC (average precision) {ap:.3f}")
    cv = cross_val_score(model(), x, y, cv=StratifiedKFold(5, shuffle=True, random_state=42), scoring="roc_auc")
    print(f"5-fold CV ROC AUC: {cv.mean():.3f} +/- {cv.std():.3f}")
    print("Lower the threshold to catch more churners (the retention team calls them):")
    print(threshold_table(y_te, proba).round(3).to_string(index=False))
    coefs = pd.Series(clf[-1].coef_[0], index=[n.split("__")[1] for n in clf[0].get_feature_names_out()]).sort_values()
    print("Odds ratio per feature (numeric: per 1 standard deviation):")
    print(np.exp(coefs).round(2).to_string())
    return {"accuracy": accuracy_score(y_te, pred), "auc": auc, "baseline_acc": accuracy_score(y_te, base.predict(x_te)), "cv_auc": cv.mean()}


if __name__ == "__main__":
    main()
