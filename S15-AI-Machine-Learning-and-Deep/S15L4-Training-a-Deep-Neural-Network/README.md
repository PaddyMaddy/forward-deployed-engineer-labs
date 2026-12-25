# Training a Deep Neural Network in PyTorch: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Build intuition for how neural networks learn (backpropagation by hand), then train a real deep network in PyTorch and the same one in Keras 3.

## What's inside
| Folder / file | What it is |
|---|---|
| `backprop_by_hand.py` | Backpropagation by hand (numpy) checked against PyTorch autograd |
| `train_torch.py` | Deep MLP in PyTorch with early stopping and saved weights |
| `train_keras.py` | The same network in Keras 3 |
| `test_dnn.py` | Tests |
| `requirements.txt` | Packages (install torch from the CPU index first, see README) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Linear and Logistic Regression and Model Evaluation", "Neural Networks: Perceptrons, Loss, Activations and Backpropagation" (neural network theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install PyTorch for CPU first (small download, no GPU needed): `uv pip install torch --index-url https://download.pytorch.org/whl/cpu` (or `pip install ...`). With an NVIDIA GPU, pick your CUDA build on pytorch.org instead.
4. Install the rest: `uv pip install -r requirements.txt`.

## Steps (same order as the video)
1. Run `python backprop_by_hand.py` and compare the gradients.
2. Run `python train_torch.py` and watch the loss fall and the early stop.
3. Run `python train_keras.py`.
4. Run `pytest -q`.

## Expected output
```
max difference, hand-written vs autograd gradients: 1.3877787807814457e-17
XOR predictions: [0.004, 0.999, 0.999, 0.0] -> rounded [0, 1, 1, 0]
same network, seed 3: [0.5, 0.5, 1.0, 0.0] -> stuck: dead ReLUs (units that never activate get no gradient)
...
early stop at epoch 24 (no val improvement for 6 epochs)
parameters: 17,226   best val acc 0.976   TEST ACCURACY 0.958
keras 3.15.1 on the 'torch' backend: 19 epochs, 17,226 parameters, TEST ACCURACY 0.953
```

## Troubleshooting
- pip downloads a 2 GB+ torch wheel -> Use the CPU index URL shown in Setup
- Keras: 'No module named tensorflow' -> Set KERAS_BACKEND=torch (the script does this) or install TensorFlow
- Accuracy differs a little -> Other CPUs or library versions change the last digits; above 0.93 is expected

## Try it yourself
- Your task from the video: change the hidden layers in `train_torch.py` from 128 and 64 to 256 and 128 and run it again. Record the parameter count, the epoch where early stopping ends, and the test accuracy.
- Remove the dropout layers and compare train loss vs validation accuracy (overfitting).
- Swap ReLU for GELU.
- Change hidden sizes to (256, 128, 64) and compare parameters and accuracy.

## What this lab covers
Build intuition for how neural networks learn (backpropagation by hand), then train a real deep network in PyTorch and the same one in Keras 3.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup (CPU PyTorch)
2. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
