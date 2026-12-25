"""A deep neural network in PyTorch: an MLP that reads 8x8 handwritten digits (scikit-learn's digits dataset).

Shows the whole loop: tensors and DataLoader, layers and activations, loss, optimizer, backpropagation,
validation with early stopping, dropout, saving and reloading the weights, and the final test accuracy.
"""
from __future__ import annotations

import argparse
import copy
from pathlib import Path

import numpy as np
import torch
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

HERE = Path(__file__).parent


def seed_everything(seed: int = 42) -> None:
    torch.manual_seed(seed)
    np.random.seed(seed)


def data(seed: int = 42):
    d = load_digits()
    x = (d.data / 16.0).astype(np.float32)          # pixels 0..16 -> 0..1
    y = d.target.astype(np.int64)
    x_tmp, x_te, y_tmp, y_te = train_test_split(x, y, test_size=0.2, stratify=y, random_state=seed)
    x_tr, x_va, y_tr, y_va = train_test_split(x_tmp, y_tmp, test_size=0.2, stratify=y_tmp, random_state=seed)
    t = lambda a, b: TensorDataset(torch.from_numpy(a), torch.from_numpy(b))
    return t(x_tr, y_tr), t(x_va, y_va), t(x_te, y_te)


class MLP(nn.Module):
    def __init__(self, hidden: tuple[int, ...] = (128, 64), dropout: float = 0.2):
        super().__init__()
        layers, width = [], 64
        for h in hidden:
            layers += [nn.Linear(width, h), nn.ReLU(), nn.Dropout(dropout)]
            width = h
        layers.append(nn.Linear(width, 10))         # logits; CrossEntropyLoss applies softmax itself
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x)


@torch.no_grad()
def accuracy(model: nn.Module, ds: TensorDataset) -> float:
    model.eval()
    x, y = ds.tensors
    return (model(x).argmax(1) == y).float().mean().item()


def train(epochs: int = 40, lr: float = 1e-3, patience: int = 6, verbose: bool = True, seed: int = 42):
    seed_everything(seed)
    tr, va, te = data(seed)
    model = MLP()
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    loss_fn = nn.CrossEntropyLoss()
    loader = DataLoader(tr, batch_size=64, shuffle=True)
    best, best_state, bad, history = 0.0, None, 0, []
    for epoch in range(1, epochs + 1):
        model.train()
        total = 0.0
        for xb, yb in loader:
            optimizer.zero_grad()
            logits = model(xb)                        # forward pass
            loss = loss_fn(logits, yb)
            loss.backward()                           # backpropagation: gradients for every weight
            optimizer.step()                          # gradient step
            total += loss.item() * len(xb)
        val = accuracy(model, va)
        history.append((epoch, total / len(tr), val))
        if verbose and (epoch == 1 or epoch % 5 == 0):
            print(f"epoch {epoch:>2}  train loss {total / len(tr):.4f}  val acc {val:.3f}")
        if val > best:
            best, best_state, bad = val, copy.deepcopy(model.state_dict()), 0
        else:
            bad += 1
            if bad >= patience:
                if verbose:
                    print(f"early stop at epoch {epoch} (no val improvement for {patience} epochs)")
                break
    model.load_state_dict(best_state)
    return model, history, accuracy(model, te)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=40)
    a = ap.parse_args()
    model, history, test_acc = train(a.epochs)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"parameters: {n_params:,}   best val acc {max(h[2] for h in history):.3f}   TEST ACCURACY {test_acc:.3f}")
    (HERE / "models").mkdir(exist_ok=True)
    torch.save(model.state_dict(), HERE / "models" / "digits_mlp.pt")
    again = MLP()
    again.load_state_dict(torch.load(HERE / "models" / "digits_mlp.pt", weights_only=True))
    print("reloaded from models/digits_mlp.pt, test accuracy", round(accuracy(again, data()[2]), 3))
