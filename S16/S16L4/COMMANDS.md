# Running a Transformer and Visualizing Attention: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

## 2. Run

```bash
python inspect_model.py
python generate_step_by_step.py
python attention.py
pytest -q
```
