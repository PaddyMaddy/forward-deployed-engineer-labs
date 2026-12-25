"""The text model again in Keras 3 (backend: PyTorch by default; TensorFlow or JAX also work)."""
import os

os.environ.setdefault("KERAS_BACKEND", "torch")

import keras  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402

from nnlab.text import Vocab, load  # noqa: E402


def pad(seqs, length=24):
    out = np.zeros((len(seqs), length), dtype="int32")
    for i, s in enumerate(seqs):
        out[i, :min(len(s), length)] = s[:length]
    return out


def main(epochs: int = 60) -> float:
    keras.utils.set_random_seed(42)
    texts, labels = load()
    classes = sorted(set(labels))
    x_tr, x_te, y_tr, y_te = train_test_split(texts, labels, test_size=0.3, stratify=labels, random_state=42)
    vocab = Vocab(x_tr)
    xtr, xte = pad([vocab.encode(t) for t in x_tr]), pad([vocab.encode(t) for t in x_te])
    ytr, yte = np.array([classes.index(l) for l in y_tr]), np.array([classes.index(l) for l in y_te])
    model = keras.Sequential([keras.Input(shape=(24,), dtype="int32"), keras.layers.Embedding(len(vocab.itos), 48, mask_zero=True),
                              keras.layers.GlobalAveragePooling1D(), keras.layers.Dropout(0.3), keras.layers.Dense(len(classes), activation="softmax")])
    model.compile(optimizer=keras.optimizers.AdamW(1e-2), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    model.fit(xtr, ytr, epochs=epochs, batch_size=16, verbose=0)
    acc = model.evaluate(xte, yte, verbose=0)[1]
    print(f"keras {keras.__version__} ({keras.backend.backend()} backend) text model: test accuracy {acc:.3f}")
    return float(acc)


if __name__ == "__main__":
    main()
