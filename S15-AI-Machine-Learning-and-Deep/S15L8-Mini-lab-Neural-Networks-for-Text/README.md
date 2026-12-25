# Neural Networks for Text, Sequences and Images: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Build and compare neural networks for three data types with one training loop, and learn when a simple baseline is the better choice.

## What's inside
| Folder / file | What it is |
|---|---|
| `nnlab/` | Package |
| `keras_text.py` | The text model in Keras 3 |
| `data/` | Generates the 1,000 sample tickets |
| `tests/` | Tests |
| `requirements.txt` | Packages (torch from the CPU index first) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Linear and Logistic Regression and Model Evaluation", "Training a Deep Neural Network in PyTorch", "Image Classification with a CNN and Sequences with an LSTM"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install PyTorch for CPU first (small download, no GPU needed): `uv pip install torch --index-url https://download.pytorch.org/whl/cpu` (or `pip install ...`). With an NVIDIA GPU, pick your CUDA build on pytorch.org instead.
4. Install the rest: `uv pip install -r requirements.txt`.

## Steps (same order as the video)
1. Run `python data/make_tickets.py`.
2. Run `python -m nnlab all` and open reports/summary.md.
3. Decide which model you would deploy for each task and why.
4. Run `python keras_text.py`.
5. Run the tests.

## Expected output
```
text: ticket queue         baseline 0.973 (TF-IDF + logistic regression)  NN 0.980 (EmbeddingBag network, 51,173 params, 1.8 s)
   hand-written check set (new wording, 20 tickets): baseline 0.90  NN 0.70
sequence: latency pattern  baseline 0.893 (4 summary stats + logistic regression)  NN 0.993 (GRU (recurrent), 3,459 params, 5.9 s)
image: handwritten digit   baseline 0.962 (logistic regression on 64 pixels)  NN 0.991 (CNN + augmentation, 10,026 params, 4.2 s)
wrote reports/summary.md
```

## Troubleshooting
- Very different text results -> Small data makes text models jumpy; that is the lesson: check on new wording before trusting a test score
- Training is slow -> It needs about 15 seconds on a laptop CPU; close other heavy apps or lower epochs

## Try it yourself
- Add 20 more hand-written tickets to data/check_tickets.csv and re-run.
- Give the text network character n-grams and see if the new-wording score improves.
- Add a fourth latency pattern (a sudden step up) to sequence.py.

## What this lab covers
Build and compare neural networks for three data types with one training loop, and learn when a simple baseline is the better choice.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup (CPU PyTorch)
2. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
