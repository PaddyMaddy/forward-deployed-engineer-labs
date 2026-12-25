# Changes to these exercise files

- `requirements.txt`: `(no uvicorn)` is now `uvicorn`.
- `COMMANDS.md`: `uvicorn api:app --port 8000` is now `pip install uvicorn (first), then uvicorn api:app --port 8000`. Uvicorn is missing from requirements.txt.
- `langchain-core` is now listed in `requirements.txt` (the embeddings code imports it).
- Added a list of programs to install first (Tesseract OCR, FFmpeg) with the install command for Windows, Ubuntu and macOS.
