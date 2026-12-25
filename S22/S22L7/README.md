# A Multimodal Document Assistant: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match OCR engines, TTS APIs, Vision-capable LLM APIs, Whisper-class STT, document AI services as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Combine vision, OCR, speech and retrieval into one assistant that shows where every answer came from and knows when to ask a person.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `api.py` | FastAPI: POST /documents (upload), GET /review, POST /ask |
| `audio_tools.py` | Audio conversion and VAD (from the lecture "Speech, a Voice Assistant and Multimodal Retrieval") |
| `baseline_classifier.py` | OCR + rules classifier (from the lecture "Image Q&A, Vision Prompting and Document Classification") |
| `conftest.py` | Creates the sample images/audio before the tests |
| `demo.py` | Uploads every sample, shows the review queue, asks four questions |
| `doc_assistant.py` | Ingest, classify, extract, review queue, multimodal index, cited answers |
| `embeddings.py` | Local hashing embedding model (offline stand-in for a real embedding model) |
| `make_audio.py` | Generates the sample recording |
| `make_samples.py` | Generates the sample document images into data/images/ (PaddyMaddy sample data) |
| `ocr_pipeline.py` | Invoice OCR pipeline (from the lecture "An OCR Pipeline with Tables, Bounding Boxes and Human Review") |
| `requirements.txt` | Packages (minimum versions) |
| `schemas.py` | Classification schema |
| `stt.py` | Speech to text engines (from the lecture "Speech, a Voice Assistant and Multimodal Retrieval") |
| `test_doc_assistant.py` | Tests: types and review queue, citations to boxes and times, abstention, upload checks |
| `vision_requests.py` | Vision model requests (from the lecture "Image Q&A, Vision Prompting and Document Classification") |
| `data/` | Sample call transcript |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Image Q&A, Vision Prompting and Document Classification", "An OCR Pipeline with Tables, Bounding Boxes and Human Review", "Speech, a Voice Assistant and Multimodal Retrieval"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install Tesseract 5.x and ffmpeg.
5. Run `python make_samples.py` and `python make_audio.py`.

## Steps (same order as the video)
1. Run `python demo.py`.
2. Read the review queue.
3. Start the API and upload your own document.
4. Run `pytest -q`.

## Expected output
```
ingested error_809_screenshot.png         type=screenshot     status=auto-approved fields={'error_code': '809'}
ingested invoice_pm-inv-2041.png          type=invoice        status=auto-approved fields={'invoice_number': 'PM-INV-2041', 'invoice_date': '11/18/2026', 'po_number': 'PO-2026-0007', 'subtotal': '8,440.00', 'tax': '696.30', 'total': '9,136.30'}
ingested invoice_pm-inv-2041_scan.png     type=invoice        status=needs review  fields={'invoice_number': None, 'invoice_date': '11/18/2026', 'po_number': 'PO-2026-0007', 'subtotal': '8,440.00', 'tax': None, 'total': '9,136.30'}
ingested receipt_cafe.png                 type=receipt        status=auto-approved fields={'date': '11/20/2026'}
ingested shipping_label_so-1006.png       type=shipping_label status=auto-approved fields={'order': 'SO-1006'}
ingested support_call.wav                 type=recording      status=-             fields=[[0.6, 3.42], [4.38, 8.01], [9.0, 11.61]]

review queue:
  invoice_pm-inv-2041_scan.png: invoice_number = None (not found)
  invoice_pm-inv-2041_scan.png: po_number = 'PO-2026-0007' (low OCR confidence 0.78)
  invoice_pm-inv-2041_scan.png: subtotal = '8,440.00' (lines add up to 0.00)
  invoice_pm-inv-2041_scan.png: tax = None (tax is not 8.25% of the subtotal)
  invoice_pm-inv-2041_scan.png: total = '9,136.30' (subtotal + tax != total)

Q: What does the docking station cost per unit?
A: Docking station 2 260.00 520.00 [1] Docking station 2 260.00 520.00 [2]
   [1] invoice_pm-inv-2041.png (image, box (62, 501, 981, 31), score 0.26)
   [2] invoice_pm-inv-2041_scan.png (image, box (30, 204, 392, 19), score 0.26)

Q: Which error did the caller report on the call?
A: e Error 809 [1] Caller (sample): Hi, the VPN shows error 809 every time I connect from the hotel. [2]
   [1] error_809_screenshot.png (image, box (180, 190, 247, 61), score 0.13)
   [2] support_call.wav (audio, 0.6-3.4 s, score 0.13)

Q: Who is the shipping label for order SO-1006 addressed to?
A: Order SO-1006 Weight 4.2 kg Parcel 1 of 1 [1] SHIP TO / Summit Parts (sample) / Receiving dock 3 / 1200 Example Ave / Denver, CO 80202 / FROM: PaddyMaddy Warehouse, Austin, TX / Order SO-1006 Weight 4.2 kg Parcel 1 of 1 [2]
   [1] shipping_label_so-1006.png (image, box (51, 365, 538, 23), score 0.33)
   [2] shipping_label_so-1006.png (image, whole page (0, 0, 900, 600), score 0.2)

Q: What is our parental leave policy?
A: I can't find that in the documents you gave me.
```

## Troubleshooting
- Uploads of PDFs are refused -> Convert pages to PNG first (e.g. pdftoppm) or add a PDF branch with a PDF library
- Answers quote OCR noise -> That is the offline extractive answer; a model writes a clean sentence from the same cited evidence

## Try it yourself
- Add an endpoint that returns the image crop of a citation.
- Ask the vision model only for images in the review queue.

## What this lab covers
Combine vision, OCR, speech and retrieval into one assistant that shows where every answer came from and knows when to ask a person.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Programs to install first

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
