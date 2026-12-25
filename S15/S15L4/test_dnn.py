import numpy as np

import backprop_by_hand as bp
import train_keras
import train_torch


def test_hand_gradients_match_autograd():
    p = bp.init(0)
    _, _, mine = bp.forward_backward(p)
    auto = bp.autograd_grads(p)
    for k in p:
        assert np.allclose(mine[k], auto[k], atol=1e-10)


def test_xor_is_learned():
    _, out = bp.train(steps=3000)
    assert (out.ravel() > 0.5).astype(int).tolist() == [0, 1, 1, 0]


def test_torch_mlp_learns_digits():
    model, history, test_acc = train_torch.train(epochs=25, verbose=False)
    assert test_acc > 0.93
    assert history[-1][1] < history[0][1]          # training loss went down


def test_keras_version_matches():
    assert train_keras.keras.__version__.startswith("3.")
    assert train_keras.main(epochs=25) > 0.93
