# Changes to these exercise files

- `COMMANDS.md`: `curl -G -u ap.bot:change-me-locally "http://127.0.0.1:8082/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_Supplier" --data-urlencode "\$filter=TaxNumber2 eq '84-2718465'"` is now `curl.exe -G -u "ap.bot:$env:SAP_PASSWORD" "http://127.0.0.1:8082/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_Supplier" --data-urlencode "`$filter=TaxNumber2 eq '84-2718465'"`.
- `COMMANDS.md`: `SAP_BASE_URL=http://127.0.0.1:8082 uvicorn app.api:app --port 8000` is now `uvicorn app.api:app --port 8000`.
- `COMMANDS.md`: `curl -F file=@data/invoices/INV-2026-0418.pdf localhost:8000/invoices` is now `curl.exe -F file=@data/invoices/INV-2026-0418.pdf localhost:8000/invoices`.
- `COMMANDS.md`: `curl -F file=@data/invoices/SCAN-0420.pdf localhost:8000/invoices` is now `curl.exe -F file=@data/invoices/SCAN-0420.pdf localhost:8000/invoices`.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `COMMANDS.md`: `curl -X POST -H "X-Reviewer: maddy@paddymaddy.com" localhost:8000/invoices/2/approve` is now `curl.exe -X POST -H "X-Reviewer: maddy@paddymaddy.com" localhost:8000/invoices/2/approve`.
- `COMMANDS.md`: `pytest -q` is now `cd ..; pytest -q`.
- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .venv\Scripts\activate`.
- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them from the project folder (the final folder, where app, sap_mock, scripts, tests and ui are).`. Section 1 itself starts with cd final; app, sap_mock and the sample data are inside final.
- Sample email addresses of the team are replaced with example addresses.
