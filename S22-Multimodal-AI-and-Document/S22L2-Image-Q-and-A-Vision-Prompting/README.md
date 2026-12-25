# Image Q&A, Vision Prompting and Document Classification: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Vision-capable LLM APIs as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Use vision models well: prepare images, prompt for structured output, compare providers, and measure them against a cheap local baseline.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `baseline_classifier.py` | Local baseline: Tesseract OCR + rules, with confidence and key fields |
| `classify_docs.py` | Classifies every sample and scores it; --provider for a vision model; --show-request |
| `conftest.py` | Creates the sample images/audio before the tests |
| `image_qa.py` | Answers a question about the error screenshot |
| `make_samples.py` | Generates the sample document images into data/images/ (PaddyMaddy sample data) |
| `requirements.txt` | Packages (minimum versions) |
| `schemas.py` | DocClassification output schema |
| `test_vision.py` | Tests: baseline accuracy, review flag, request shapes, screenshot answer |
| `vision_requests.py` | Image preparation (size cap, base64) and request bodies for OpenAI, Anthropic and Gemini; validated replies |
| `data/` | Expected type of each sample image |
| `prompts/` | Vision prompt for classification |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- LLM APIs
- Tesseract installed (see README)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install Tesseract 5.x (Windows: the UB Mannheim installer; macOS: `brew install tesseract`; Ubuntu: `sudo apt install tesseract-ocr`).
5. Run `python make_samples.py` to create the sample images.

## Steps (same order as the video)
1. Create the samples.
2. Print the three request bodies.
3. Run the baseline classifier.
4. Ask about the screenshot.
5. Optional: run a vision model.
6. Run `pytest -q`.

## Expected output
```
invoice_pm-inv-2041.png          invoice         conf 0.95  {"invoice_number": "PM-INV-2041", "total": "9,136.30", "date": "11/18/2026"}
invoice_pm-inv-2041_scan.png     invoice         conf 0.66  {"total": "9,136.30", "date": "11/18/2026"}  -> human review (low OCR confidence)
receipt_cafe.png                 receipt         conf 0.94  {"date": "11/20/2026"}
shipping_label_so-1006.png       shipping_label  conf 0.93  {"order": "SO-1006"}
error_809_screenshot.png         screenshot      conf 0.95  {"error_code": "809"}
accuracy 5/5 (baseline)
$ python image_qa.py
The screenshot shows PaddyMaddy Connect with Error 809: "The network connection between your computer and the VPN server could not be established." (profile PaddyMaddy-UDP, OCR confidence 0.95). Next step: Your network blocks the VPN port: switch PaddyMaddy Connect to the TLS fallback profile (Settings > Profile > PaddyMaddy-TLS) and connect again. [KB-IT-001]
$ python classify_docs.py --show-request
image (1240, 1000) image/png, base64 92,152 chars
--- openai (gpt-6.1-terra) request body, 1,359 chars shown:
{"model": "gpt-6.1-terra", "input": [{"role": "user", "content": [{"type": "input_text", "text": "You classify business documents for PaddyMaddy's intake team.\nLook at the image and return JSON that matches the schema exactly:\n- doc_type: one of invoice, receipt, shipping_label, screenshot, other\n- confidence: 0 to 1, lower it when the image is blurred, cut off or rotated\n- key_fields: only values you can READ in...
--- anthropic (claude-sonnet-5-5) request body, 1,370 chars shown:
{"model": "claude-sonnet-5-5", "max_tokens": 1024, "messages": [{"role": "user", "content": [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "iVBORw0KGgoAAAANSUhEUgAA..."}}, {"type": "text", "text": "You classify business documents for PaddyMaddy's intake team.\nLook at the image and return JSON that matches the schema exactly:\n- doc_type: one of invoice, receipt, shipping_label, sc...
--- gemini (gemini-4-hydrogen) request body, 1,249 chars shown:
{"model": "gemini-4-hydrogen", "input": [{"type": "text", "text": "You classify business documents for PaddyMaddy's intake team.\nLook at the image and return JSON that matches the schema exactly:\n- doc_type: one of invoice, receipt, shipping_label, screenshot, other\n- confidence: 0 to 1, lower it when the image is blurred, cut off or rotated\n- key_fields: only values you can READ in the image (invoice number, tot...
```

## Troubleshooting
- `TesseractNotFoundError` -> Install Tesseract and add it to PATH (or set pytesseract.pytesseract.tesseract_cmd)
- A vision model returns text instead of JSON -> Use the provider's structured output (OpenAI text.format json_schema, Gemini response_format) and validate with Pydantic
- The model obeys text written inside an image -> Treat image text as data: say so in the prompt and never let it trigger tools (prompt injection)

## Try it yourself
- Add a purchase order image and a new doc_type.
- Rotate the invoice 10 degrees and watch the confidence drop.

## What this lab covers
Use vision models well: prepare images, prompt for structured output, compare providers, and measure them against a cheap local baseline.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set up
2. Run
3. Vision models (keys needed)
4. Programs to install first

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
