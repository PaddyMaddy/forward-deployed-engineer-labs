# A Multimodal Document Assistant: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
python make_samples.py
python make_audio.py
python demo.py
pip install uvicorn (first), then uvicorn api:app --port 8000
pytest -q
```

## Programs to install first

These tools are programs, not Python packages, so `pip` does not install them. Install them once, then open a new terminal:

- Tesseract OCR: Windows `winget install --id UB-Mannheim.TesseractOCR -e`; Ubuntu `sudo apt install -y tesseract-ocr`; macOS `brew install tesseract`
- FFmpeg: Windows `winget install --id Gyan.FFmpeg -e`; Ubuntu `sudo apt install -y ffmpeg`; macOS `brew install ffmpeg`
