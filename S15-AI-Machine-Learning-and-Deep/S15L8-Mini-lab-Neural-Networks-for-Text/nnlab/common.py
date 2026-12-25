"""Shared training loop: one function trains any of the three models the same way."""
from __future__ import annotations

import copy
import random

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset


def seed_everything(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


@torch.no_grad()
def predict(model: nn.Module, ds: Dataset, batch_size: int = 256) -> tuple[np.ndarray, np.ndarray]:
    model.eval()
    preds, ys = [], []
    for xb, yb in DataLoader(ds, batch_size=batch_size, collate_fn=getattr(ds, "collate", None)):
        preds.append(model(xb).argmax(1))
        ys.append(yb)
    return torch.cat(preds).numpy(), torch.cat(ys).numpy()


def fit(model: nn.Module, train: Dataset, val: Dataset, epochs: int = 30, lr: float = 2e-3, batch_size: int = 32,
        patience: int = 8, weight_decay: float = 1e-4) -> list[tuple[int, float, float]]:
    """AdamW + cross-entropy, keeps the weights of the best validation epoch (early stopping)."""
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    loss_fn = nn.CrossEntropyLoss()
    best, best_state, bad, history = -1.0, None, 0, []
    for epoch in range(1, epochs + 1):
        model.train()
        total, n = 0.0, 0
        for xb, yb in DataLoader(train, batch_size=batch_size, shuffle=True, collate_fn=getattr(train, "collate", None)):
            opt.zero_grad()
            loss = loss_fn(model(xb), yb)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            total, n = total + loss.item() * len(yb), n + len(yb)
        p, y = predict(model, val)
        acc = float((p == y).mean())
        history.append((epoch, total / n, acc))
        if acc > best:
            best, best_state, bad = acc, copy.deepcopy(model.state_dict()), 0
        else:
            bad += 1
            if bad >= patience:
                break
    model.load_state_dict(best_state)
    return history
