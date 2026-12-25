# A Simple RAG Pipeline and Resume-to-Job Semantic Search: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## 2. RAG

```bash
python -m minirag ask "Is SMS okay for MFA?"
python -m minirag eval
```

## 3. Matching

```bash
python -m matcher.match
```

## 4. Tests

```bash
cd tests; pytest -q
```
