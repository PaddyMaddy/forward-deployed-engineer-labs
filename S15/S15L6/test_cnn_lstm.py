import subprocess
import sys
from pathlib import Path

import cnn_digits
import lstm_forecast

HERE = Path(__file__).parent


def test_cnn_beats_the_mlp_level():
    _, acc = cnn_digits.train(epochs=12, verbose=False)
    assert acc > 0.96


def test_cnn_shapes():
    import torch
    m = cnn_digits.DigitCNN()
    assert m.features(torch.zeros(2, 1, 8, 8)).shape == (2, 32, 4, 4)
    assert m(torch.zeros(2, 1, 8, 8)).shape == (2, 10)


def test_series_is_reproducible():
    before = (HERE / "data" / "daily_tickets.csv").read_text()
    subprocess.run([sys.executable, "make_series.py"], cwd=HERE, check=True, capture_output=True)
    assert (HERE / "data" / "daily_tickets.csv").read_text() == before


def test_lstm_beats_seasonal_naive():
    r = lstm_forecast.run(epochs=80, verbose=False)
    assert r["lstm_mae"] < r["naive_mae"]
