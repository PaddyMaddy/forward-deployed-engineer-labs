"""Create data/audio/support_call.wav: a synthetic 16 kHz mono recording with three bursts of sound separated by silence.
It stands in for a recorded support call (no voices are recorded or synthesised for this course); its words are in
support_call.transcript.json, a sample transcript written for the exercise."""
import math
import struct
import wave
from pathlib import Path

RATE = 16000
PLAN = [(0.0, 0.6, 0), (0.6, 3.4, 220), (3.4, 4.4, 0), (4.4, 8.0, 180), (8.0, 9.0, 0), (9.0, 11.6, 240), (11.6, 12.4, 0)]


def make(path=Path(__file__).parent / "data" / "audio" / "support_call.wav"):
    frames = bytearray()
    for start, end, hz in PLAN:
        for i in range(int((end - start) * RATE)):
            t = i / RATE
            amp = 0 if hz == 0 else 9000 * (0.6 + 0.4 * math.sin(2 * math.pi * 3 * t)) * math.sin(2 * math.pi * hz * t)
            frames += struct.pack("<h", int(amp))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes(bytes(frames))
    return path


if __name__ == "__main__":
    print("written", make())
