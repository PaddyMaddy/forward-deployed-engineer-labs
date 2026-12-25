"""Sequences: tell normal, slowly degrading and spiky API-latency traces apart with a GRU; baseline: summary stats."""
from __future__ import annotations

import numpy as np
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import TensorDataset

from .common import fit, predict, seed_everything

CLASSES = ["normal", "degrading", "spiky"]


def make_traces(n_per_class: int = 200, length: int = 48, seed: int = 0) -> tuple[np.ndarray, np.ndarray]:
    """Synthetic p95 latency (ms) sampled every 30 minutes for one day. Sample data, fixed seed."""
    rng = np.random.default_rng(seed)
    t = np.arange(length)
    xs, ys = [], []
    for label in range(3):
        for _ in range(n_per_class):
            base = rng.uniform(90, 160) * (1 + 0.15 * np.sin(2 * np.pi * (t + rng.integers(48)) / 48))
            noise = rng.normal(0, rng.uniform(4, 12), length)
            x = base + noise
            if label == 1:                                     # slow leak: grows after a random start
                start = rng.integers(8, 30)
                x = x + np.clip(t - start, 0, None) * rng.uniform(1.0, 3.0)
            if label == 2:                                     # 2-4 short spikes, same average level
                for s in rng.choice(length, rng.integers(2, 5), replace=False):
                    x[s] += rng.uniform(60, 140)
            xs.append(x)
            ys.append(label)
    return np.array(xs, dtype=np.float32), np.array(ys)


def features(x: np.ndarray) -> np.ndarray:
    t = np.arange(x.shape[1])
    slope = np.polyfit(t, x.T, 1)[0]
    return np.c_[x.mean(1), x.std(1), slope, x.max(1) - np.median(x, 1)]


class GRUClassifier(nn.Module):
    def __init__(self, hidden: int = 32):
        super().__init__()
        self.gru = nn.GRU(input_size=1, hidden_size=hidden, batch_first=True)
        self.out = nn.Linear(hidden, len(CLASSES))

    def forward(self, x):
        _, h = self.gru(x)
        return self.out(h[-1])


def run(seed: int = 42, epochs: int = 40) -> dict:
    seed_everything(seed)
    x, y = make_traces()
    x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=0.25, stratify=y, random_state=seed)
    base = LogisticRegression(max_iter=3000).fit(features(x_tr), y_tr)
    mean, std = x_tr.mean(), x_tr.std()
    to_ds = lambda a, b: TensorDataset(torch.from_numpy(((a - mean) / std)[..., None]), torch.from_numpy(b))
    model = GRUClassifier()
    fit(model, to_ds(x_tr, y_tr), to_ds(x_te, y_te), epochs=epochs, lr=5e-3, batch_size=32, patience=10)
    p, yy = predict(model, to_ds(x_te, y_te))
    return {"task": "sequence: latency pattern", "n_train": len(x_tr), "n_test": len(x_te),
            "baseline": "4 summary stats + logistic regression", "baseline_acc": accuracy_score(y_te, base.predict(features(x_te))),
            "nn": "GRU (recurrent)", "nn_acc": float((p == yy).mean()), "params": sum(q.numel() for q in model.parameters())}
