# Text Preprocessing, Features and NER with spaCy: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match spaCy, Hugging Face as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Use spaCy and scikit-learn to clean, represent and extract information from text, and see how a transformer tokenizer sees the same words.

## What's inside
| Folder / file | What it is |
|---|---|
| `preprocess.py` | spaCy preprocessing and normalization |
| `features.py` | Bag of words, TF-IDF, similarity, does lemmatizing help? |
| `ner.py` | spaCy NER plus custom entities, displaCy page |
| `hf_tokens.py` | Subword tokens; optional Hugging Face NER |
| `data/` | Four sample messages |
| `test_nlp.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Linear and Logistic Regression and Model Evaluation", "NLP Essentials: Tokenization, Representation and Entities" (NLP theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install PyTorch for CPU first: `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`, then `uv pip install -r requirements.txt`.
4. Download the spaCy model: `python -m spacy download en_core_web_sm`.

## Steps (same order as the video)
1. Run preprocess.py, features.py and ner.py in order.
2. Open outputs/entities.html.
3. Run hf_tokens.py (add --ner for the larger optional model).
4. Run the tests.

## Expected output
```
ner.py
  spaCy model only : [('Paddy', 'GPE'), ('312.40', 'MONEY'), ('12 November', 'DATE'), ('Acme Retail', 'PERSON'), ('5 business days', 'DATE')]
  + EntityRuler    : [('Paddy', 'PERSON'), ('312.40', 'MONEY'), ('PM-INV-1042', 'INVOICE_ID'), ('12 November', 'DATE'), ('Acme Retail', 'PERSON'), ('5 business days', 'DATE')]
features.py
5-fold accuracy: raw text 0.954  vs  spaCy lemmas without stop words 0.954
hf_tokens.py
'PaddyMaddy'             -> ['paddy', '##mad', '##dy']
```

## Troubleshooting
- Can't find model 'en_core_web_sm' -> Run `python -m spacy download en_core_web_sm`
- A pattern never matches -> Print `[t.text for t in nlp(text)]`: patterns match spaCy's tokens, not your idea of words

## Try it yourself
- Add a pattern for asset tags like PM-LT-0101.
- Try en_core_web_md or en_core_web_trf and compare the entities.
- Add bigrams to features.py and compare accuracy.

## What this lab covers
Use spaCy and scikit-learn to clean, represent and extract information from text, and see how a transformer tokenizer sees the same words.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Run

See `CHANGES.md` for what was corrected compared with the first version of these files.
