# An OCR Pipeline with Tables, Bounding Boxes and Human Review: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match OCR engines, document AI services as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Turn scanned documents into trusted data: positions and confidence for every value, checks that catch OCR mistakes, and a human in the loop for the rest.

## What's inside
| Folder / file | What it is |
|---|---|
| `.env.example` | Placeholders for your own keys (copy to .env) |
| `annotate.py` | Draws word boxes colored by confidence and the field boxes |
| `cloud_adapters.py` | Azure Document Intelligence in Foundry Tools (prebuilt-invoice) and Amazon Textract (AnalyzeExpense) mapped to the same fields |
| `conftest.py` | Creates the sample images/audio before the tests |
| `make_samples.py` | Generates the sample document images into data/images/ (PaddyMaddy sample data) |
| `ocr_pipeline.py` | Words with boxes and confidence -> lines -> fields and table -> arithmetic checks -> review list |
| `requirements.txt` | Packages (minimum versions) |
| `review.py` | Human review: show flagged fields, apply corrections, re-check, record the reviewer |
| `test_ocr_pipeline.py` | Tests: clean invoice approved, scan to review, reviewer closes the case, annotation image |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Image Q&A, Vision Prompting and Document Classification"

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install Tesseract 5.x (see the lecture "Image Q&A, Vision Prompting and Document Classification"). On Windows the installer does not add it to PATH: add `C:\Program Files\Tesseract-OCR` to PATH and open a new terminal, then check with `tesseract --version`.
5. Run `python make_samples.py`.

## Steps (same order as the video)
1. Run the pipeline on the clean invoice.
2. Run it on the scan.
3. Draw the boxes.
4. Review and correct the scan.
5. Optional: try a managed document-AI service.
6. Run `pytest -q`.

## Expected output
```
invoice_pm-inv-2041.png: 64 words, mean confidence 0.94, status: AUTO-APPROVED
  invoice_number  PM-INV-2041    conf 0.91  box (961, 115, 149, 18)  
  invoice_date    11/18/2026     conf 0.96  box (896, 150, 134, 20)  
  po_number       PO-2026-0007   conf 0.93  box (62, 245, 319, 18)  
  subtotal        8,440.00       conf 0.95  box (962, 595, 104, 21)  
  tax             696.30         conf 0.96  box (962, 640, 81, 18)  
  total           9,136.30       conf 0.96  box (961, 685, 117, 21)  
  table:
    Developer laptop 16-inch | 2 | 3,200.00 | 6,400.00   [ok]
    27-inch monitor | 4 | 380.00 | 1,520.00   [ok]
    Docking station | 2 | 260.00 | 520.00   [ok]
$ python ocr_pipeline.py data/images/invoice_pm-inv-2041_scan.png
invoice_pm-inv-2041_scan.png: 55 words, mean confidence 0.52, status: NEEDS REVIEW
  invoice_number  None           conf 0.00  box None  not found
  invoice_date    11/18/2026     conf 0.48  box (445, 78, 58, 11)  
  po_number       PO-2026-0007   conf 0.88  box (30, 130, 150, 23)  
  subtotal        844000         conf 0.15  box (488, 300, 47, 11)  lines add up to 0.00
  tax             None           conf 0.00  box None  tax is not 8.25% of the subtotal
  total           9.136.30       conf 0.15  box (489, 345, 47, 11)  subtotal + tax != total
  table:
  REVIEW invoice_number: None -> not found
  REVIEW invoice_date: '11/18/2026' -> low OCR confidence 0.48
  REVIEW subtotal: '844000' -> lines add up to 0.00
  REVIEW tax: None -> tax is not 8.25% of the subtotal
  REVIEW total: '9.136.30' -> subtotal + tax != total
$ python annotate.py data/images/invoice_pm-inv-2041_scan.png
out/invoice_pm-inv-2041_scan_boxes.png: 55 word boxes, 42 below 0.80 (red)
$ python review.py out/invoice_pm-inv-2041_scan.json
TO REVIEW invoice_number  value=None             reason: not found
TO REVIEW invoice_date    value='11/18/2026'     reason: low OCR confidence 0.48
TO REVIEW subtotal        value='844000'         reason: lines add up to 0.00
TO REVIEW tax             value=None             reason: tax is not 8.25% of the subtotal
TO REVIEW total           value='9.136.30'       reason: subtotal + tax != total
$ python review.py out/invoice_pm-inv-2041_scan.json --by Maddy --set invoice_number=PM-INV-2041 --set tax=696.30
STILL OPEN by Maddy: corrected ['invoice_number', 'tax']; problems left: ['total']
$ python review.py out/invoice_pm-inv-2041_scan.json --by Maddy --set invoice_number=PM-INV-2041 --set tax=696.30 --set subtotal=8,440.00 --set total=9,136.30
APPROVED by Maddy: corrected ['invoice_number', 'tax', 'subtotal', 'total']; problems left: none
```
The scan's words, confidences and boxes depend on your Tesseract version and the font `make_samples.py` finds (this run: Tesseract 5.5 on Windows, Arial). Correct every field the review list shows, using the values printed on the invoice.

## Troubleshooting
- Table columns come out mixed up -> Use --psm 6 (one block) so a row stays one line, and widen the 25 px tolerance for your layout
- Everything goes to review -> Scan at 300 dpi; check MIN_CONF on a sample set before lowering it
- `TesseractNotFoundError` -> Tesseract is not on PATH; on Windows add `C:\Program Files\Tesseract-OCR` to PATH and open a new terminal

## Try it yourself
- Add a check that the due date is after the invoice date.
- Store the reviewer's corrections and measure how often each field needs one.

## What this lab covers
Turn scanned documents into trusted data: positions and confidence for every value, checks that catch OCR mistakes, and a human in the loop for the rest.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Run
2. Corrections (use these instead)
3. Programs to install first

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- SIM, the two managed services need paid cloud accounts and keys

See `CHANGES.md` for what was corrected compared with the first version of these files.
