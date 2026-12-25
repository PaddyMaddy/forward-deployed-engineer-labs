# Quick Operator Tools with Gradio and Streamlit: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Setup

```bash
uv venv
uv pip install -r requirements.txt
```

## 2. Gradio

```bash
python gradio_app.py
python -c "from gradio_client import Client; print(Client('http://127.0.0.1:7860/').predict('My laptop battery is swelling', api_name='/triage'))"
```

## 3. Streamlit

```bash
streamlit run streamlit_app.py
```

## 4. Tests

```bash
pytest -q
```
