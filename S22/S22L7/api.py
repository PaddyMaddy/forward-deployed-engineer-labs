"""HTTP API: upload documents, see the review queue, ask questions.  uvicorn api:app --port 8000  (docs at /docs)"""
import shutil
import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel

from doc_assistant import DocAssistant

ALLOWED = {".png", ".jpg", ".jpeg", ".wav"}
MAX_BYTES = 10 * 1024 * 1024
app = FastAPI(title="PaddyMaddy Multimodal Document Assistant", version="1.0.0")
assistant = DocAssistant()
STORE = Path(tempfile.gettempdir()) / "paddymaddy-docs"


class Question(BaseModel):
    question: str


@app.post("/documents")
async def upload(file: UploadFile):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED:
        raise HTTPException(415, f"unsupported file type {suffix}; allowed: {sorted(ALLOWED)}")
    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "file larger than 10 MB")
    STORE.mkdir(exist_ok=True)
    path = STORE / Path(file.filename).name                     # never trust the client's folder names
    path.write_bytes(data)
    if suffix == ".wav":
        sidecar = Path("data/audio") / (path.stem + ".transcript.json")
        if sidecar.exists():                                     # the offline STT stand-in reads the sample transcript
            shutil.copy(sidecar, path.with_suffix(".transcript.json"))
    return assistant.ingest(path)


@app.get("/review")
def review_queue():
    return assistant.review


@app.post("/ask")
def ask(q: Question):
    return assistant.ask(q.question)
