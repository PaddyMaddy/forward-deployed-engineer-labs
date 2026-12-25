"""A small CNN for 8x8 digit images, next to the MLP of the PyTorch demo: convolution sees neighbouring pixels together."""
from __future__ import annotations

import numpy as np
import torch
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, TensorDataset


def data(seed: int = 42):
    d = load_digits()
    x = (d.images / 16.0).astype(np.float32)[:, None, :, :]     # (N, 1 channel, 8, 8)
    y = d.target.astype(np.int64)
    x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=0.2, stratify=y, random_state=seed)
    return TensorDataset(torch.from_numpy(x_tr), torch.from_numpy(y_tr)), TensorDataset(torch.from_numpy(x_te), torch.from_numpy(y_te))


class DigitCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1), nn.ReLU(),     # 16 x 8 x 8: edges and strokes
            nn.Conv2d(16, 32, kernel_size=3, padding=1), nn.ReLU(),    # 32 x 8 x 8: combinations of strokes
            nn.MaxPool2d(2),                                           # 32 x 4 x 4
            nn.Dropout(0.25),
        )
        self.head = nn.Sequential(nn.Flatten(), nn.Linear(32 * 4 * 4, 64), nn.ReLU(), nn.Linear(64, 10))

    def forward(self, x):
        return self.head(self.features(x))


@torch.no_grad()
def accuracy(model, ds) -> float:
    model.eval()
    x, y = ds.tensors
    return (model(x).argmax(1) == y).float().mean().item()


def train(epochs: int = 15, verbose: bool = True):
    torch.manual_seed(42)
    tr, te = data()
    model = DigitCNN()
    opt = torch.optim.AdamW(model.parameters(), lr=2e-3)
    loss_fn = nn.CrossEntropyLoss()
    for epoch in range(1, epochs + 1):
        model.train()
        for xb, yb in DataLoader(tr, batch_size=64, shuffle=True):
            opt.zero_grad()
            loss_fn(model(xb), yb).backward()
            opt.step()
        if verbose and epoch % 5 == 0:
            print(f"epoch {epoch:>2}  test acc {accuracy(model, te):.3f}")
    return model, accuracy(model, te)


if __name__ == "__main__":
    model, acc = train()
    n = sum(p.numel() for p in model.parameters())
    print(f"CNN: {n:,} parameters, TEST ACCURACY {acc:.3f}")
    x, y = data()[1].tensors
    wrong = (model(x).argmax(1) != y).nonzero().ravel()[:5].tolist()
    print("first mistakes (true -> predicted):", [(int(y[i]), int(model(x[i:i + 1]).argmax())) for i in wrong])
