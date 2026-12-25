# OCR, Layout Extraction, Confidence Scores and Invoice Validation: Commands

Every command shown in the video, in order. Run them from the project folder (the `final` folder of these exercise files, where `app`, `scripts` and `tests` are).

## 1. Setup

Windows PowerShell:

```powershell
cd final
uv venv
.venv\Scripts\activate
uv pip install -r requirements.txt
```

macOS / Linux (bash):

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
```

## 2. Run

```bash
python scripts/make_samples.py
python -m app.pipeline data/invoices
pytest -q
```

## 3. Live Document Intelligence (your Azure resource; not shown in the video, where this call is simulated)

Windows PowerShell (type your own endpoint and key; never save the key in a file you share):

```powershell
$env:DOCINTEL_ENDPOINT="https://<your-resource>.cognitiveservices.azure.com"
$env:DOCINTEL_KEY="<your key>"
python -c "import os; from app.extractors.docai import AzureDocumentIntelligence as A; print(A(os.environ['DOCINTEL_ENDPOINT'], os.environ['DOCINTEL_KEY']).extract('data/invoices/SCAN-0420.pdf').fields['total'])"
```

macOS / Linux (bash):

```bash
export DOCINTEL_ENDPOINT=https://<your-resource>.cognitiveservices.azure.com DOCINTEL_KEY=<your key>
python -c "import os; from app.extractors.docai import AzureDocumentIntelligence as A; print(A(os.environ['DOCINTEL_ENDPOINT'], os.environ['DOCINTEL_KEY']).extract('data/invoices/SCAN-0420.pdf').fields['total'])"
```

SCAN-0420.pdf in this lab is a page of gray bars with no printed text, so a live call on it is unlikely to return invoice fields; try it with a scanned invoice of your own.