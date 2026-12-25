"""Text: classify support tickets into queues with an embedding-bag network; baseline TF-IDF + logistic regression."""
from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path

import numpy as np
import torch
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from torch import nn
from torch.utils.data import Dataset

from .common import fit, predict, seed_everything

DATA = Path(__file__).resolve().parents[1] / "data" / "tickets.csv"
CHECK = Path(__file__).resolve().parents[1] / "data" / "check_tickets.csv"     # hand-written, different wording
TOKEN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def tokenize(text: str) -> list[str]:
    words = TOKEN.findall(text.lower())
    return words + [f"{a}_{b}" for a, b in zip(words, words[1:])]      # unigrams + bigrams


class Vocab:
    def __init__(self, texts: list[str], min_count: int = 1):
        counts = Counter(t for x in texts for t in tokenize(x))
        self.itos = ["<unk>"] + sorted(t for t, c in counts.items() if c >= min_count)
        self.stoi = {t: i for i, t in enumerate(self.itos)}

    def encode(self, text: str) -> list[int]:
        """Known tokens only; unseen words are skipped (an untrained <unk> vector would only add noise)."""
        return [self.stoi[t] for t in tokenize(text) if t in self.stoi] or [0]


class TicketDataset(Dataset):
    def __init__(self, texts, labels, vocab: Vocab, classes: list[str]):
        self.ids = [vocab.encode(t) for t in texts]
        self.y = [classes.index(l) for l in labels]

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        return self.ids[i], self.y[i]

    @staticmethod
    def collate(batch):
        ids = [torch.tensor(x) for x, _ in batch]
        offsets = torch.tensor([0] + [len(x) for x in ids[:-1]]).cumsum(0)
        return (torch.cat(ids), offsets), torch.tensor([y for _, y in batch])


class TextNet(nn.Module):
    def __init__(self, vocab_size: int, n_classes: int, dim: int = 48):
        super().__init__()
        self.emb = nn.EmbeddingBag(vocab_size, dim, mode="mean", padding_idx=0)   # averages the word vectors of a ticket
        self.drop = nn.Dropout(0.3)
        self.out = nn.Linear(dim, n_classes)

    def forward(self, batch):
        ids, offsets = batch
        return self.out(self.drop(self.emb(ids, offsets)))


def load(path: Path = DATA):
    with path.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return [r["text"] for r in rows], [r["queue"] for r in rows]


def run(seed: int = 42, epochs: int = 60) -> dict:
    seed_everything(seed)
    texts, labels = load()
    classes = sorted(set(labels))
    x_tr, x_te, y_tr, y_te = train_test_split(texts, labels, test_size=0.3, stratify=labels, random_state=seed)
    base = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True), LogisticRegression(max_iter=2000, C=10)).fit(x_tr, y_tr)
    bp = base.predict(x_te)
    vocab = Vocab(x_tr)
    tr, te = TicketDataset(x_tr, y_tr, vocab, classes), TicketDataset(x_te, y_te, vocab, classes)
    model = TextNet(len(vocab.itos), len(classes))
    fit(model, tr, te, epochs=epochs, lr=1e-2, batch_size=16, patience=15)
    p, y = predict(model, te)
    result = {"task": "text: ticket queue", "n_train": len(x_tr), "n_test": len(x_te),
              "baseline": "TF-IDF + logistic regression", "baseline_acc": accuracy_score(y_te, bp),
              "nn": "EmbeddingBag network", "nn_acc": float((p == y).mean()), "nn_macro_f1": f1_score(y, p, average="macro"),
              "params": sum(q.numel() for q in model.parameters()), "model": model, "vocab": vocab, "classes": classes}
    cx, cy = load(CHECK)                    # new wording the model never saw: the honest test
    result["check_baseline_acc"] = accuracy_score(cy, base.predict(cx))
    result["check_nn_acc"] = float(np.mean([classify(result, t) == q for t, q in zip(cx, cy)]))
    return result


def classify(result: dict, text: str) -> str:
    model, vocab = result["model"], result["vocab"]
    model.eval()
    with torch.no_grad():
        logits = model((torch.tensor(vocab.encode(text)), torch.tensor([0])))
    return result["classes"][int(np.argmax(logits.numpy()))]
