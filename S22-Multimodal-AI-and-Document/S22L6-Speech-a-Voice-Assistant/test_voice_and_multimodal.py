from audio_tools import read_wav, segments, to_16k_mono
from multimodal_index import build, search
from stt import transcribe

AUDIO = "data/audio/support_call.wav"


def test_vad_finds_the_three_turns():
    segs = segments(AUDIO)
    tr = transcribe(AUDIO, "sample")
    assert len(segs) == len(tr) == 3
    for (a, b), s in zip(segs, tr):
        assert abs(a - s["start"]) < 0.1 and abs(b - s["end"]) < 0.1


def test_ffmpeg_conversion(tmp_path):
    import shutil
    import pytest
    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg not installed")
    out = to_16k_mono(AUDIO, tmp_path / "x.wav")
    samples, rate = read_wav(out)
    assert rate == 16000 and len(samples) > 16000 * 12


def test_one_search_over_text_images_and_audio():
    items = build()
    assert {i.modality for i in items} == {"text", "image", "audio"}
    top = search(items, "hotel wifi expense", k=1)[0][0]
    assert top.modality == "audio" and top.locator == "00:09.0-00:11.6"
    img = search(items, "error 809 network connection", k=1, modality="image")[0][0]
    assert img.source == "error_809_screenshot.png" and img.locator.startswith("box (")
    txt = search(items, "VPN shows error 809 every time I connect from the hotel", k=1, modality="text")[0][0]
    assert txt.source == "vpn-access.md" and "error 809" in txt.text
