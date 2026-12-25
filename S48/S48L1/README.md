# OCR, Layout Extraction, Confidence Scores and Invoice Validation: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Document AI, Pydantic, Next.js as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Build the extraction and validation core of an invoice automation: layout-aware text extraction, a document AI model for scans, confidence scores, business validation and routing.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | Sample generator, rules and the saved Document AI result. Work here. |
| `final/app/` | Models, extractors, validation, pipeline |
| `final/tests/` | 8 tests (they create the sample PDFs first) |
| `final/data/docai/` | Saved analyze result for the scanned sample |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Document processing, Pydantic
- For the live Document AI call: an Azure subscription and a Document Intelligence resource

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Run `python scripts/make_samples.py` to create the four sample PDFs.

## Steps (same order as the video)
1. Create the sample invoices and open them.
2. Build the models and the text-layer extractor.
3. Build the Document Intelligence client and parser.
4. Write the validation rules.
5. Run the pipeline on the folder.
6. Run the tests.

## Expected output
```
file                 method       decision min conf  issues
BC-77812.pdf         pdf-text     review       0.99  NO_PO(po_number)
INV-2026-0418.pdf    pdf-text     auto         0.99  -
INV-2026-0419.pdf    pdf-text     review       0.99  TOTAL_MISMATCH(total)
SCAN-0420.pdf        document-ai  review       0.62  LOW_CONFIDENCE(supplier_ein), LOW_CONFIDENCE(po_number), LOW_CONFIDENCE(total)
```

## Troubleshooting
- FileNotFoundError for a PDF -> Run `python scripts/make_samples.py` first
- A field is always missing -> Labels must match the PDF exactly (e.g. 'Invoice No:'); print the lines with `lines(words)` to see them
- Document Intelligence 404 -> Use the /documentintelligence/ path and api-version 2024-11-30 (the old /formrecognizer/ path is for v3.x)

## Try it yourself
- Add a rule: due date must be after the invoice date.
- Lower the threshold to 0.6 and see what would have been posted without review (and why that is risky).

## What this lab covers
Build the extraction and validation core of an invoice automation: layout-aware text extraction, a document AI model for scans, confidence scores, business validation and routing.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Setup
2. Run
3. Live Document Intelligence (your Azure resource; not shown in the video, where this call is simulated)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files
- Same Studio screen (purchase order 71 percent, total 62 percent from the saved result)

See `CHANGES.md` for what was corrected compared with the first version of these files.
