# A Scam-Message Detector and a Review-Insight Generator: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

## 2. Data

```bash
python data/make_messages.py
python data/make_reviews.py
```

## 3. Scam detector

```bash
python -m minilab.evaluate
python -m minilab.evaluate --local
```

## 4. Review insights

```bash
python -m minilab.insights
```

## 5. Look inside the embedding model

```bash
python explain_attention.py "URGENT: buy gift cards for a client today and keep it confidential"
```

## 6. Tests

```bash
cd tests; pytest -q
```
