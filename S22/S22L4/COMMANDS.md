# An OCR Pipeline with Tables, Bounding Boxes and Human Review: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
python make_samples.py
python ocr_pipeline.py
python ocr_pipeline.py data/images/invoice_pm-inv-2041_scan.png
python annotate.py data/images/invoice_pm-inv-2041_scan.png
python review.py out/invoice_pm-inv-2041_scan.json
python review.py out/invoice_pm-inv-2041_scan.json --by Maddy --set invoice_number=PM-INV-2041 --set tax=696.30
python review.py out/invoice_pm-inv-2041_scan.json --by Maddy --set invoice_number=PM-INV-2041 --set tax=696.30 --set subtotal=8,440.00 --set total=9,136.30
pytest -q
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `... --set subtotal=8,440.00 --set total=9,136.30`: ... --set "subtotal=8,440.00" --set "total=9,136.30". PowerShell 5.1 splits an unquoted value at the comma.

## Programs to install first

These tools are programs, not Python packages, so `pip` does not install them. Install them once, then open a new terminal:

- Tesseract OCR: Windows `winget install --id UB-Mannheim.TesseractOCR -e`; Ubuntu `sudo apt install -y tesseract-ocr`; macOS `brew install tesseract`
