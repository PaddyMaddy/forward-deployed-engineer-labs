import subprocess
import sys
from pathlib import Path

import classification
import regression

HERE = Path(__file__).parent


def test_data_is_reproducible(tmp_path):
    before = (HERE / "data" / "ticket_effort.csv").read_text()
    subprocess.run([sys.executable, "make_data.py"], cwd=HERE, check=True, capture_output=True)
    assert (HERE / "data" / "ticket_effort.csv").read_text() == before


def test_regression_beats_the_mean_baseline():
    r = regression.main()
    assert r["linear regression"]["MAE"] < 0.6 * r["baseline (mean)"]["MAE"]
    assert r["linear regression"]["R2"] > 0.7 and r["cv_mae"] < 2.5


def test_classifier_is_useful_where_accuracy_is_not_enough():
    r = classification.main()
    assert r["auc"] > 0.75 and r["cv_auc"] > 0.75
    assert r["accuracy"] > r["baseline_acc"] - 0.02


def test_lower_threshold_raises_recall():
    x, y = classification.load()
    proba = classification.model().fit(x, y).predict_proba(x)[:, 1]
    t = classification.threshold_table(y, proba)
    assert list(t["recall"]) == sorted(t["recall"])
