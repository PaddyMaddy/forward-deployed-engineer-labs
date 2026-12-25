# Conversation Memory, Debugging and First Output Evaluation: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

## 2. Memory and traces

```bash
python chat_demo.py
```

## 3. Evaluation

```bash
python evaluate.py --model local
python evaluate.py --model sample
```

## 4. Tests

```bash
pytest -q
```
