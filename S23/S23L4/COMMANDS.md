# Building and Cleaning an Instruction-Tuning Dataset: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
uv venv; .venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## 2. Look at public formats

```bash
python explore_public.py
```

## 3. Build the datasets

```bash
python build_sft_dataset.py
python build_pref_dataset.py
pytest -q
```
