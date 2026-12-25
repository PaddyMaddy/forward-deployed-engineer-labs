"""Speech-to-text behind one function, three engines.
- sample : reads the sample transcript next to the audio file (offline stand-in used in this exercise)
- openai : OpenAI gpt-transcribe (whisper-1 and gpt-4o-transcribe are deprecated, shutdown 2027-02-26)
- local  : open-weight Whisper on your own machine with faster-whisper (downloads the model once)"""
from __future__ import annotations

import json
from pathlib import Path


def transcribe(path: str | Path, engine: str = "sample") -> list[dict]:
    path = Path(path)
    if engine == "sample":
        return json.loads(path.with_suffix(".transcript.json").read_text())["segments"]
    if engine == "openai":
        from openai import OpenAI
        with path.open("rb") as fh:
            r = OpenAI().audio.transcriptions.create(model="gpt-transcribe", file=fh)
        return [{"start": 0.0, "end": None, "speaker": "", "text": r.text}]
    if engine == "local":
        from faster_whisper import WhisperModel                      # pip install faster-whisper
        model = WhisperModel("small", device="cpu", compute_type="int8")
        segs, _ = model.transcribe(str(path), vad_filter=True)
        return [{"start": round(s.start, 2), "end": round(s.end, 2), "speaker": "", "text": s.text.strip()} for s in segs]
    raise ValueError(engine)
