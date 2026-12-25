"""An LSTM forecasts tomorrow's ticket volume from the last 28 days, and must beat the seasonal-naive baseline
("same as 7 days ago") to be worth deploying."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn

HERE = Path(__file__).parent
WINDOW = 28


def windows(series: np.ndarray, window: int = WINDOW):
    x = np.stack([series[i:i + window] for i in range(len(series) - window)])
    y = series[window:]
    return x[..., None].astype(np.float32), y.astype(np.float32)   # (samples, time steps, features=1)


class Forecaster(nn.Module):
    def __init__(self, hidden: int = 32):
        super().__init__()
        self.lstm = nn.LSTM(input_size=1, hidden_size=hidden, batch_first=True)
        self.out = nn.Linear(hidden, 1)

    def forward(self, x):
        seq, (h_n, c_n) = self.lstm(x)          # h_n: the memory after the last day
        return self.out(h_n[-1]).squeeze(-1)


def run(epochs: int = 150, verbose: bool = True) -> dict:
    torch.manual_seed(0)
    s = pd.read_csv(HERE / "data" / "daily_tickets.csv")["tickets"].to_numpy(dtype=np.float32)
    split = len(s) - 90                                      # last 90 days = test
    mean, std = s[:split].mean(), s[:split].std()            # scale with training statistics only
    z = (s - mean) / std
    x, y = windows(z)
    n_train = split - WINDOW
    xt, yt = torch.from_numpy(x[:n_train]), torch.from_numpy(y[:n_train])
    xv, yv = torch.from_numpy(x[n_train:]), y[n_train:]
    model = Forecaster()
    opt = torch.optim.Adam(model.parameters(), lr=5e-3)
    for epoch in range(1, epochs + 1):
        model.train()
        perm = torch.randperm(len(xt))
        for i in range(0, len(xt), 64):
            idx = perm[i:i + 64]
            opt.zero_grad()
            loss = nn.functional.mse_loss(model(xt[idx]), yt[idx])
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)   # keeps recurrent gradients from exploding
            opt.step()
        if verbose and epoch % 50 == 0:
            print(f"epoch {epoch:>3}  train MSE (scaled) {loss.item():.4f}")
    model.eval()
    with torch.no_grad():
        pred = model(xv).numpy() * std + mean
    actual = yv * std + mean
    naive = s[split - 7:len(s) - 7]                           # value from 7 days earlier
    result = {"lstm_mae": float(np.abs(pred - actual).mean()), "naive_mae": float(np.abs(naive - actual).mean())}
    if verbose:
        print(f"last 90 days  MAE  seasonal-naive {result['naive_mae']:.1f}  LSTM {result['lstm_mae']:.1f} tickets/day")
        print("last 7 days (actual vs LSTM):", list(zip(actual[-7:].round().astype(int).tolist(), pred[-7:].round().astype(int).tolist())))
    return result


if __name__ == "__main__":
    run()
