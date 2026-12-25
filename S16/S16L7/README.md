# A Scam-Message Detector and a Review-Insight Generator: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Anthropic and Gemini APIs; Groq; Ollama, BertViz, Hugging Face Transformers, OpenAI as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build and honestly compare classic, embedding and LLM approaches for a client's scam-message problem, and turn 120 reviews into numbers and a summary an executive can trust.

## What's inside
| Folder / file | What it is |
|---|---|
| `minilab/` | Package |
| `explain_attention.py` | BertViz view of the embedding model |
| `providers.py` | Provider interface (from the lecture "Prompt Patterns, Sampling Settings, Model Choice and Token Cost") |
| `local_model.py` | Local model (from the lecture "Prompt Patterns, Sampling Settings, Model Choice and Token Cost") |
| `data/` | Generates 600 sample messages |
| `samples/` | Recorded LLM answers for the check set (used without a key) |
| `.env.example` | Keys (placeholders only) |
| `tests/` | Tests |
| `requirements.txt` | Packages (torch from the CPU index first) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Running a Transformer and Visualizing Attention", "Prompt Patterns, Sampling Settings, Model Choice and Token Cost"
- Optional: an Anthropic key (classifier) and a Gemini key (summary)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install PyTorch for CPU first: `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`, then `uv pip install -r requirements.txt`.
4. Download the spaCy model: `python -m spacy download en_core_web_sm`.
5. The first run downloads the model from Hugging Face (about 270 MB for SmolLM2-135M-Instruct, about 90 MB for all-MiniLM-L6-v2) into your Hugging Face cache; later runs are offline. Model files are never part of these exercise files.
6. Optional: copy `.env.example` to `.env` and add ANTHROPIC_API_KEY / GEMINI_API_KEY.

## Steps (same order as the video)
1. Generate the data (already included).
2. Run `python -m minilab.evaluate --local` and compare the rows.
3. Decide which detector you would deploy, and why.
4. Run `python -m minilab.insights` and compare the LLM summary with the template summary.
5. Run `python explain_attention.py`.
6. Run the tests.

## Expected output
```
model                    test F1 check recall check prec. check F1 $ / 1k msgs  source
tfidf                      1.000         0.90        0.82     0.86      0.0000  run
embeddings                 1.000         0.80        1.00     0.89      0.0000  run
llm (claude-haiku-5-5)         -         0.90        1.00     0.95      0.0310  SAMPLE
local (SmolLM2-135M)           -         0.00        0.00     0.00      0.0000  run, 20 unparseable

120 reviews, 208 sentences, average 2.92 stars
tone classifier: 36 seed + 34 weakly labelled sentences; accuracy on 14 hand-labelled sentences 1.00
aspect         mentions complaints avg stars  top complaint
mobile app           41        61%      2.71  The mobile app crashes when I attach a photo.
price                36        53%      2.97  The price went up 30 percent this year.
notifications        26        65%      2.69  Too many notifications, I cannot mute them per queue.
```

## Troubleshooting
- OSError: [E050] Can't find model 'en_core_web_sm' -> Run `python -m spacy download en_core_web_sm`
- The local model row is all 'unparseable' -> Expected: a 135M model cannot follow a JSON contract; use a bigger model (Ollama) or an API
- LLM labels 'unknown' -> The parser refused invalid JSON; route those messages to a person

## Try it yourself
- Add 10 more hand-written messages, including two new scam types, and re-run.
- Combine the embedding model with the red-flag count as a second feature.
- Add an aspect 'performance' to reviews.py and its words.

## What this lab covers
Build and honestly compare classic, embedding and LLM approaches for a client's scam-message problem, and turn 120 reviews into numbers and a summary an executive can trust.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Data
3. Scam detector
4. Review insights
5. Look inside the embedding model
6. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Paid Anthropic API key is never typed

See `CHANGES.md` for what was corrected compared with the first version of these files.
