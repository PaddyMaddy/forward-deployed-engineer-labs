# Image Classification with a CNN and Sequences with an LSTM: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup (CPU PyTorch)

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

## 2. Run

```bash
python cnn_digits.py
python make_series.py
python lstm_forecast.py
pytest -q
```
