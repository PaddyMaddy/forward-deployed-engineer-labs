"""Photos and voice notes. Both are injectable: the lab reads sidecar files; production calls a multimodal model and a
speech-to-text model (English + Spanish) with the same return shape."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol


class Vision(Protocol):
    def assess(self, photo: Path, description: str) -> dict: ...


class Speech(Protocol):
    def transcribe(self, audio: Path) -> str: ...


class LabelsFileVision:
    """Lab stand-in: <photo>.labels.json holds what a multimodal model returned for that photo."""

    def assess(self, photo: Path, description: str) -> dict:
        return json.loads(Path(str(photo)).read_text(encoding="utf-8"))


class TranscriptFileSpeech:
    """Lab stand-in: voice_note.transcript.txt holds what speech-to-text returned for voice_note.m4a."""

    def transcribe(self, audio: Path) -> str:
        p = audio.with_name(audio.stem + ".transcript.txt") if audio.suffix != ".txt" else audio
        return p.read_text(encoding="utf-8").strip() if p.exists() else ""


class WhisperSpeech:
    """Production option on your own GPU/CPU: faster-whisper (pip install faster-whisper). Not used in the tests."""

    def __init__(self, size: str = "large-v3"):
        from faster_whisper import WhisperModel
        self.model = WhisperModel(size, compute_type="int8")

    def transcribe(self, audio: Path) -> str:
        segments, _ = self.model.transcribe(str(audio), vad_filter=True)
        return " ".join(s.text.strip() for s in segments)
