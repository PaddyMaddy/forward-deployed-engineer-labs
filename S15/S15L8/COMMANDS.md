# Neural Networks for Text, Sequences and Images: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup (CPU PyTorch)

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

## 2. Run

```bash
python data/make_tickets.py
python -m nnlab all
python -m nnlab text
python keras_text.py
cd tests; pytest -q
```
