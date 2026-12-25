# Image Classification with a CNN and Sequences with an LSTM: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Train a convolutional network on images and a recurrent network on a time series, and check both against simple baselines.

## What's inside
| Folder / file | What it is |
|---|---|
| `cnn_digits.py` | CNN for the digit images |
| `make_series.py` | Generates two years of daily ticket volume (sample data) |
| `data/` | 729 days of sample ticket volume |
| `lstm_forecast.py` | LSTM forecaster vs the seasonal-naive baseline |
| `test_cnn_lstm.py` | Tests |
| `requirements.txt` | Packages (torch from the CPU index first) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Training a Deep Neural Network in PyTorch", "Vision and Sequence Models: CNNs, RNNs, LSTMs and Why Transformers Won" (CNN / RNN theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install PyTorch for CPU first (small download, no GPU needed): `uv pip install torch --index-url https://download.pytorch.org/whl/cpu` (or `pip install ...`). With an NVIDIA GPU, pick your CUDA build on pytorch.org instead.
4. Install the rest: `uv pip install -r requirements.txt`.

## Steps (same order as the video)
1. Run `python cnn_digits.py` and look at its mistakes.
2. Run `python make_series.py` (data/ already has the file).
3. Run `python lstm_forecast.py` and compare its MAE with the baseline.
4. Run `pytest -q`.

## Expected output
```
epoch  5  test acc 0.953
epoch 10  test acc 0.978
epoch 15  test acc 0.981
CNN: 38,282 parameters, TEST ACCURACY 0.981
...
last 90 days  MAE  seasonal-naive 9.5  LSTM 8.2 tickets/day
```

## Troubleshooting
- RuntimeError: Expected 4D input -> Conv2d wants (batch, channels, height, width): add the channel axis with [:, None]
- LSTM loss becomes nan -> Keep the scaling (z-scores) and the gradient clipping

## Try it yourself
- Forecast 7 days ahead instead of 1.
- Swap the LSTM for a GRU and compare MAE.
- Add a third conv layer and watch parameters and accuracy.

## What this lab covers
Train a convolutional network on images and a recurrent network on a time series, and check both against simple baselines.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup (CPU PyTorch)
2. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
