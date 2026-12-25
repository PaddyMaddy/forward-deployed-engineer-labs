"""Images: digits with a CNN trained on slightly shifted copies (data augmentation); baseline: logistic regression on pixels."""
from __future__ import annotations

import numpy as np
import torch
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import TensorDataset

from .common import fit, predict, seed_everything


class ShiftedDigits(TensorDataset):
    """Each time an image is drawn it moves by up to 1 pixel: more varied training data for free."""

    def __getitem__(self, i):
        x, y = super().__getitem__(i)
        dx, dy = np.random.randint(-1, 2, size=2)
        return torch.roll(x, shifts=(int(dy), int(dx)), dims=(1, 2)), y


class SmallCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(1, 16, 3, padding=1), nn.BatchNorm2d(16), nn.ReLU(),
            nn.Conv2d(16, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),
            nn.Flatten(), nn.Dropout(0.3), nn.Linear(32 * 16, 10))

    def forward(self, x):
        return self.net(x)


def run(seed: int = 42, epochs: int = 25) -> dict:
    seed_everything(seed)
    d = load_digits()
    x = (d.images / 16.0).astype(np.float32)
    x_tr, x_te, y_tr, y_te = train_test_split(x, d.target, test_size=0.25, stratify=d.target, random_state=seed)
    base = LogisticRegression(max_iter=3000).fit(x_tr.reshape(len(x_tr), -1), y_tr)
    tr = ShiftedDigits(torch.from_numpy(x_tr[:, None]), torch.from_numpy(y_tr))
    te = TensorDataset(torch.from_numpy(x_te[:, None]), torch.from_numpy(y_te))
    model = SmallCNN()
    fit(model, tr, te, epochs=epochs, lr=3e-3, batch_size=64, patience=8)
    p, yy = predict(model, te)
    return {"task": "image: handwritten digit", "n_train": len(x_tr), "n_test": len(x_te),
            "baseline": "logistic regression on 64 pixels", "baseline_acc": accuracy_score(y_te, base.predict(x_te.reshape(len(x_te), -1))),
            "nn": "CNN + augmentation", "nn_acc": float((p == yy).mean()), "params": sum(q.numel() for q in model.parameters())}
