# Text Preprocessing, Features and NER with spaCy: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## 2. Run

```bash
python preprocess.py
python features.py
python ner.py
python hf_tokens.py
python hf_tokens.py --ner
pytest -q
```
