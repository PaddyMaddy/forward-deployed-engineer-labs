"""Backpropagation by hand: a 2-4-1 network learns XOR with numpy, and PyTorch autograd gives the same gradients.

Forward:  h = relu(x W1 + b1);  p = sigmoid(h W2 + b2);  loss = binary cross-entropy(p, y)
Backward: the chain rule, layer by layer, from the loss back to every weight.
"""
import numpy as np
import torch

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=np.float64)
Y = np.array([[0], [1], [1], [0]], dtype=np.float64)


def init(seed: int = 0):
    rng = np.random.default_rng(seed)
    return {"W1": rng.normal(0, 1, (2, 4)), "b1": np.zeros(4), "W2": rng.normal(0, 1, (4, 1)), "b2": np.zeros(1)}


def forward_backward(p: dict, x=X, y=Y):
    z1 = x @ p["W1"] + p["b1"]
    h = np.maximum(z1, 0)                      # ReLU
    z2 = h @ p["W2"] + p["b2"]
    out = 1 / (1 + np.exp(-z2))                # sigmoid
    loss = -np.mean(y * np.log(out) + (1 - y) * np.log(1 - out))
    n = len(x)
    dz2 = (out - y) / n                        # d loss / d z2 for sigmoid + cross-entropy
    grads = {"W2": h.T @ dz2, "b2": dz2.sum(0)}
    dh = dz2 @ p["W2"].T
    dz1 = dh * (z1 > 0)                        # ReLU passes gradient only where it was active
    grads |= {"W1": x.T @ dz1, "b1": dz1.sum(0)}
    return loss, out, grads


def autograd_grads(p: dict) -> dict:
    t = {k: torch.tensor(v, requires_grad=True) for k, v in p.items()}
    h = torch.relu(torch.tensor(X) @ t["W1"] + t["b1"])
    out = torch.sigmoid(h @ t["W2"] + t["b2"])
    loss = torch.nn.functional.binary_cross_entropy(out, torch.tensor(Y))
    loss.backward()
    return {k: v.grad.numpy() for k, v in t.items()}


def train(steps: int = 3000, lr: float = 0.5, seed: int = 0, verbose: bool = True):
    p = init(seed)
    for step in range(steps + 1):
        loss, out, g = forward_backward(p)
        if verbose and step % 1000 == 0:
            print(f"step {step:>4}  loss {loss:.4f}")
        for k in p:
            p[k] -= lr * g[k]
    return p, out


if __name__ == "__main__":
    p = init(0)
    _, _, mine = forward_backward(p)
    auto = autograd_grads(p)
    print("max difference, hand-written vs autograd gradients:", max(float(np.abs(mine[k] - auto[k]).max()) for k in p))
    _, out = train()
    print("XOR predictions:", out.ravel().round(3).tolist(), "-> rounded", (out.ravel() > 0.5).astype(int).tolist())
    _, stuck = train(seed=3, verbose=False)
    print("same network, seed 3:", stuck.ravel().round(3).tolist(), "-> stuck: dead ReLUs (units that never activate get no gradient)")
