"""A voice assistant pipeline: audio in -> segments (VAD) -> transcript (STT) -> answer from the multimodal index -> speech out.
python voice_assistant.py                                     sample STT, printed reply (offline)
python voice_assistant.py --stt openai --tts local            real engines (key / OS voice needed)
python voice_assistant.py --search "error 809"                search all modalities"""
import argparse

from audio_tools import segments
from multimodal_index import build, search
from stt import transcribe
from tts import speak

AUDIO = "data/audio/support_call.wav"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stt", default="sample")
    ap.add_argument("--tts", default="print")
    ap.add_argument("--search")
    a = ap.parse_args()
    items = build(a.stt)
    if a.search:
        for it, score in search(items, a.search, k=5):
            print(f"{score:.2f}  {it.modality:<5} {it.source:<28} {it.locator:<26} {it.text[:70]}")
        raise SystemExit
    print("VAD segments (s):", segments(AUDIO))
    segs = transcribe(AUDIO, a.stt)
    question = segs[0]["text"]
    start, end = segs[0]["start"], segs[0]["end"]
    print(f"heard ({start} s): {question}" if end is None else f"heard ({start}-{end} s): {question}")
    hits = search(items, question, k=3, modality="text")
    best = hits[0][0]
    shot = search(items, "error 809 network connection", k=1, modality="image")[0][0]
    print(f"evidence: {best.source} {best.locator}; also seen in {shot.source} {shot.locator}")
    speak(f"{best.text} (source: {best.source}, {best.locator})", a.tts)
