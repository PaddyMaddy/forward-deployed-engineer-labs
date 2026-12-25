"""The same network in Keras 3. Keras runs on a backend: here PyTorch (KERAS_BACKEND=torch); TensorFlow or JAX work too."""
import os

os.environ.setdefault("KERAS_BACKEND", "torch")

import keras  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.datasets import load_digits  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402


def build() -> keras.Model:
    return keras.Sequential([
        keras.Input(shape=(64,)),
        keras.layers.Dense(128, activation="relu"),
        keras.layers.Dropout(0.2),
        keras.layers.Dense(64, activation="relu"),
        keras.layers.Dropout(0.2),
        keras.layers.Dense(10, activation="softmax"),
    ])


def main(epochs: int = 40, verbose: int = 0) -> float:
    keras.utils.set_random_seed(42)
    d = load_digits()
    x, y = (d.data / 16.0).astype("float32"), d.target
    x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=0.2, stratify=y, random_state=42)
    model = build()
    model.compile(optimizer=keras.optimizers.AdamW(1e-3), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    stop = keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=6, restore_best_weights=True)
    hist = model.fit(x_tr, y_tr, validation_split=0.2, epochs=epochs, batch_size=64, callbacks=[stop], verbose=verbose)
    _, acc = model.evaluate(x_te, y_te, verbose=0)
    print(f"keras {keras.__version__} on the '{keras.backend.backend()}' backend: {len(hist.history['loss'])} epochs, "
          f"{model.count_params():,} parameters, TEST ACCURACY {acc:.3f}")
    return float(acc)


if __name__ == "__main__":
    main()
