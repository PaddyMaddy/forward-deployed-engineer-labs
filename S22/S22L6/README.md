# Speech, a Voice Assistant and Multimodal Retrieval: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Whisper-class STT, TTS APIs as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Add voice to an assistant and search across text, images and recordings with one index that points back to the exact place in each file.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `audio_tools.py` | ffmpeg conversion to 16 kHz mono and energy VAD |
| `conftest.py` | Creates the sample images/audio before the tests |
| `embeddings.py` | Local hashing embedding model (offline stand-in for a real embedding model) |
| `make_audio.py` | Generates data/audio/support_call.wav (synthetic sound bursts standing in for a call) |
| `make_samples.py` | Generates the sample document images into data/images/ (PaddyMaddy sample data) |
| `multimodal_index.py` | One index over text lines, image OCR lines (with boxes) and audio segments (with times) |
| `requirements.txt` | Packages (minimum versions) |
| `stt.py` | Speech to text: sample stand-in, OpenAI gpt-transcribe, local faster-whisper |
| `test_voice_and_multimodal.py` | Tests: VAD vs transcript, ffmpeg conversion, cross-modal search |
| `tts.py` | Text to speech: printed stand-in, OS voices (pyttsx3), OpenAI Speech API (deprecated models noted) |
| `voice_assistant.py` | Audio in -> VAD -> STT -> retrieval -> spoken answer; --search |
| `data/` | Sample transcript of the call (written for the exercise) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Image Q&A, Vision Prompting and Document Classification"
- The lecture "Query Rewriting, Multi-Query, Reranking and Compression"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install Tesseract 5.x and ffmpeg.
5. Run `python make_samples.py` and `python make_audio.py`.

## Steps (same order as the video)
1. Create the samples.
2. Run the voice assistant.
3. Search across modalities.
4. Optional: use a real STT / TTS engine with your own recording.
5. Run `pytest -q`.

## Expected output
```
$ python make_samples.py && python make_audio.py
error_809_screenshot.png           (1000, 560)  24 KB
invoice_pm-inv-2041.png            (1240, 1000)  70 KB
written data/audio/support_call.wav
$ python voice_assistant.py
VAD segments (s): [(0.6, 3.42), (4.38, 8.01), (9.0, 11.61)]
heard (0.6-3.4 s): Hi, the VPN shows error 809 every time I connect from the hotel.
evidence: vpn-access.md line 3; also seen in error_809_screenshot.png box (180, 190, 247, 61)
[assistant says] If the client shows error 809 or "connection timed out", your home router or hotel network is blocking the VPN port. (source: vpn-access.md, line 3)
$ python voice_assistant.py --search "hotel wifi expense"
0.49  audio support_call.wav             00:09.0-00:11.6            Caller (sample): Done, it connects now. Thanks, I'll claim the hotel w
0.10  audio support_call.wav             00:00.6-00:03.4            Caller (sample): Hi, the VPN shows error 809 every time I connect from
0.09  text  vpn-access.md                line 3                     If the client shows error 809 or "connection timed out", your home rou
0.08  text  expense-policy.md            line 1                     Submit expense claims in the finance portal within 30 days of the purc
0.00  text  expense-policy.md            line 2                     Meals while traveling are reimbursed up to USD 50 per day in the US an
```

## Troubleshooting
- The sample recording sounds like beeps -> By design: it is synthetic; record your own question (16 kHz mono WAV) and use --stt openai or --stt local
- whisper-1 or gpt-4o-transcribe errors after February 2027 -> They are deprecated (shutdown 2027-02-26); use gpt-transcribe or local Whisper
- VAD cuts words -> Lower the threshold or raise min_gap_s; noisy rooms need a model-based VAD (faster-whisper's vad_filter)

## Try it yourself
- Add speaker names to the search results.
- Index a second recording and ask which call mentioned expenses.

## What this lab covers
Add voice to an assistant and search across text, images and recordings with one index that points back to the exact place in each file.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Real engines (optional)
3. Programs to install first

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
