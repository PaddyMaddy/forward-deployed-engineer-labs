"""Audio basics every speech pipeline needs: convert to 16 kHz mono WAV, and find where sound is (voice activity
detection by frame energy) so long recordings can be cut into segments before transcription."""
from __future__ import annotations

import array
import shutil
import subprocess
import wave
from pathlib import Path


def to_16k_mono(src: str | Path, dst: str | Path) -> Path:
    """Any audio/video file -> 16 kHz mono 16-bit WAV with ffmpeg (what most STT models expect)."""
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found: install it from ffmpeg.org")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ac", "1", "-ar", "16000", "-sample_fmt", "s16", str(dst)], check=True)
    return Path(dst)


def read_wav(path) -> tuple[array.array, int]:
    with wave.open(str(path), "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2, "expects 16-bit mono (use to_16k_mono first)"
        return array.array("h", w.readframes(w.getnframes())), w.getframerate()


def segments(path, frame_ms: int = 30, threshold: float = 500.0, min_gap_s: float = 0.4) -> list[tuple[float, float]]:
    """Energy-based VAD: frames louder than `threshold` (RMS) are 'speech'; gaps shorter than min_gap_s are merged."""
    samples, rate = read_wav(path)
    n = int(rate * frame_ms / 1000)
    loud = []
    for i in range(0, len(samples) - n, n):
        frame = samples[i:i + n]
        rms = (sum(s * s for s in frame) / n) ** 0.5
        loud.append(rms > threshold)
    segs, start = [], None
    for i, on in enumerate(loud + [False]):
        t = i * frame_ms / 1000
        if on and start is None:
            start = t
        elif not on and start is not None:
            segs.append([start, t])
            start = None
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < min_gap_s:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    return [(round(a, 2), round(b, 2)) for a, b in merged]
