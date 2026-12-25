# Speech, a Voice Assistant and Multimodal Retrieval: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
pip install -r requirements.txt langchain-core
python make_samples.py
python make_audio.py
python voice_assistant.py
python voice_assistant.py --search "hotel wifi expense"
pytest -q
```

## 2. Real engines (optional)

```bash
pip install openai pyttsx3
$env:OPENAI_API_KEY="<your key>"
python voice_assistant.py --stt openai --tts local
pip install faster-whisper
python voice_assistant.py --stt local
```

## Programs to install first

These tools are programs, not Python packages, so `pip` does not install them. Install them once, then open a new terminal:

- Tesseract OCR: Windows `winget install --id UB-Mannheim.TesseractOCR -e`; Ubuntu `sudo apt install -y tesseract-ocr`; macOS `brew install tesseract`
- FFmpeg: Windows `winget install --id Gyan.FFmpeg -e`; Ubuntu `sudo apt install -y ffmpeg`; macOS `brew install ffmpeg`
