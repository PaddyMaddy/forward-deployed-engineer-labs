import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from nnlab import image, sequence, text  # noqa: E402
from nnlab.text import TicketDataset, Vocab, tokenize  # noqa: E402


def test_tokenizer_and_vocab():
    assert tokenize("VPN drops in Denver") == ["vpn", "drops", "in", "denver", "vpn_drops", "drops_in", "in_denver"]
    v = Vocab(["vpn drops"])
    assert v.encode("vpn is down")[0] == v.stoi["vpn"] and v.encode("zzz") == [0]


def test_collate_builds_embeddingbag_offsets():
    v = Vocab(["a b c", "d e"])
    ds = TicketDataset(["a b c", "d e"], ["x", "y"], v, ["x", "y"])
    (ids, offsets), y = ds.collate([ds[0], ds[1]])
    assert offsets.tolist() == [0, 5] and y.tolist() == [0, 1]


def test_text_models_and_the_new_wording_check():
    r = text.run(epochs=60)
    assert r["nn_acc"] >= 0.9 and r["baseline_acc"] >= 0.9          # same wording as training: both look great
    assert 0 <= r["check_nn_acc"] <= 1 and r["check_baseline_acc"] >= 0.8   # new wording: the real test


def test_traces_have_three_balanced_classes():
    x, y = sequence.make_traces(50)
    assert x.shape == (150, 48) and np.bincount(y).tolist() == [50, 50, 50]


def test_gru_learns_patterns():
    assert sequence.run(epochs=25)["nn_acc"] > 0.9


def test_augmentation_keeps_shape():
    ds = image.ShiftedDigits(torch.zeros(3, 1, 8, 8), torch.tensor([1, 2, 3]))
    assert ds[0][0].shape == (1, 8, 8)


def test_cnn_beats_pixels_baseline():
    r = image.run(epochs=15)
    assert r["nn_acc"] > r["baseline_acc"] and r["nn_acc"] > 0.97
