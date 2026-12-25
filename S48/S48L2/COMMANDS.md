# A Human Verification Screen and the SAP Lookup and Simulated Posting: Commands

Every command shown in the video, in order. Run them from the project folder (the final folder, where app, sap_mock, scripts, tests and ui are).
The video uses Windows PowerShell. The macOS / Linux (bash) form follows each Windows block.

## 1. Setup

Windows PowerShell:

```powershell
cd final
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
python scripts/make_samples.py
```

macOS / Linux:

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
python scripts/make_samples.py
```

## 2. Run the SAP mock and the API (two terminals)

The mock and the API read the local password from SAP_PASSWORD (default `change-me-locally`); set it once per terminal so it never has to be typed in a command.

Windows PowerShell:

```powershell
$env:SAP_PASSWORD="change-me-locally"
uvicorn sap_mock.mock_sap:app --port 8082
uvicorn app.api:app --port 8000
```

The API already uses http://127.0.0.1:8082 as SAP_BASE_URL; to point it elsewhere: `$env:SAP_BASE_URL="http://127.0.0.1:8082"; uvicorn app.api:app --port 8000`.

macOS / Linux:

```bash
export SAP_PASSWORD=change-me-locally
uvicorn sap_mock.mock_sap:app --port 8082
SAP_BASE_URL=http://127.0.0.1:8082 uvicorn app.api:app --port 8000
```

## 3. Try it

Windows PowerShell (`curl` is a different command in Windows PowerShell 5.1: use `curl.exe`; `--%` passes the JSON to curl.exe unchanged):

```powershell
curl.exe -G -u "ap.bot:$env:SAP_PASSWORD" "http://127.0.0.1:8082/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_Supplier" --data-urlencode "`$filter=TaxNumber2 eq '84-2718465'"
curl.exe -F file=@data/invoices/INV-2026-0418.pdf localhost:8000/invoices
curl.exe -F file=@data/invoices/SCAN-0420.pdf localhost:8000/invoices
curl.exe --% -X PUT -H "X-Reviewer: engagement-lead@example.com" -H "Content-Type: application/json" -d "{\"fields\":{\"po_number\":\"4500000124\",\"total\":\"1688.70\",\"supplier_ein\":\"84-2718465\"}}" localhost:8000/invoices/2/fields
curl.exe -X POST -H "X-Reviewer: engagement-lead@example.com" localhost:8000/invoices/2/approve
```

macOS / Linux:

```bash
curl -G -u "ap.bot:$SAP_PASSWORD" "http://127.0.0.1:8082/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_Supplier" --data-urlencode "\$filter=TaxNumber2 eq '84-2718465'"
curl -F file=@data/invoices/INV-2026-0418.pdf localhost:8000/invoices
curl -F file=@data/invoices/SCAN-0420.pdf localhost:8000/invoices
curl -X PUT -H "X-Reviewer: engagement-lead@example.com" -H "Content-Type: application/json" -d '{"fields":{"po_number":"4500000124","total":"1688.70","supplier_ein":"84-2718465"}}' localhost:8000/invoices/2/fields
curl -X POST -H "X-Reviewer: engagement-lead@example.com" localhost:8000/invoices/2/approve
```

## 4. Review UI

Windows PowerShell:

```powershell
cd ui
cp .env.example .env.local
npm install
npm run build
npm run dev
```

(The same lines work in bash on macOS / Linux.)

## 5. Tests

From the project folder (`cd ..` first if you are still in ui):

```bash
pytest -q
```
