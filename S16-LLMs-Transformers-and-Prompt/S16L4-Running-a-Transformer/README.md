# Running a Transformer and Visualizing Attention: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
See how a real transformer turns tokens into next-token probabilities, generates text one token at a time, and spreads attention over earlier tokens.

## What's inside
| Folder / file | What it is |
|---|---|
| `model_loader.py` | Loads the model once (eager attention) |
| `inspect_model.py` | Config, tokens, logits, next-token probabilities |
| `generate_step_by_step.py` | Greedy generation by hand vs model.generate() |
| `attention.py` | Attention weights, sink, heads search, heatmap and BertViz page |
| `test_transformer.py` | Offline tests with a tiny random model |
| `requirements.txt` | Packages (torch from the CPU index first) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Training a Deep Neural Network in PyTorch" (PyTorch basics), "Inside a Transformer: Attention and Autoregressive Generation" (transformer theory)
- About 1 GB of free disk space and an internet connection for the first model download

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install PyTorch for CPU first: `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`, then `uv pip install -r requirements.txt`.
4. The first run downloads the model from Hugging Face (about 270 MB for SmolLM2-135M-Instruct, about 90 MB for all-MiniLM-L6-v2) into your Hugging Face cache; later runs are offline. Model files are never part of these exercise files.

## Steps (same order as the video)
1. Run `python inspect_model.py`.
2. Run `python generate_step_by_step.py` and compare the two outputs.
3. Run `python attention.py`, then open outputs/attention_heatmap.png and outputs/head_view.html.
4. Run `pytest -q`.

## Expected output
```
HuggingFaceTB/SmolLM2-135M-Instruct: 30 layers, 9 attention heads, hidden size 576, vocabulary 49,152, 134.5M parameters, context 8,192 tokens
most likely next tokens: [(' store', 0.446), (' department', 0.073), (' team', 0.035), (' vendor', 0.028), (' supplier', 0.02)]
...
my loop:    "I'm sorry for the inconvenience, but as an IT support"
generate(): "I'm sorry for the inconvenience, but as an IT support" -> identical
...
30 layers x 9 heads; matrix per head (12, 12); causal mask respected: True
heads where 'it' looks at 'laptop' most (layer, head, weight): [(16, 5, 0.74), (13, 8, 0.73), (25, 2, 0.58)]
```

## Troubleshooting
- output_attentions returns None -> Load the model with attn_implementation='eager' (model_loader.py does)
- Download is slow or blocked -> Set HF_HOME to a folder with space; behind a proxy set HTTPS_PROXY
- Slightly different probabilities -> Another transformers or torch version can change the last digits

## Try it yourself
- In attention.py, change `TEXT` to "The printer jammed again because it was out of paper" and `NOUN` to "printer". Rerun it and note which layer and head link "it" to "printer".
- Generate 40 tokens instead of 12.
- Run inspect_model.py with MODEL_ID set to another small causal model.

## What this lab covers
See how a real transformer turns tokens into next-token probabilities, generates text one token at a time, and spreads attention over earlier tokens.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
