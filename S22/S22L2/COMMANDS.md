# Image Q&A, Vision Prompting and Document Classification: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Set up

```bash
uv venv; .venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
tesseract --version
python make_samples.py
```

## 2. Run

```bash
python classify_docs.py --show-request
python classify_docs.py
python image_qa.py
pytest -q
```

## 3. Vision models (keys needed)

```bash
pip install openai anthropic google-genai
python classify_docs.py --provider openai
python image_qa.py --provider anthropic
```

## Programs to install first

These tools are programs, not Python packages, so `pip` does not install them. Install them once, then open a new terminal:

- Tesseract OCR: Windows `winget install --id UB-Mannheim.TesseractOCR -e`; Ubuntu `sudo apt install -y tesseract-ocr`; macOS `brew install tesseract`
