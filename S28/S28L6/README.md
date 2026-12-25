# Calling a SOAP Service and Mapping Legacy Data for AI: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Work with the interfaces old systems really have: a SOAP service and a fixed-width batch file, and turn their data into something an AI app can trust.

## What's inside
| Folder / file | What it is |
|---|---|
| `wsdl/` | WSDL of the legacy service |
| `soap_server.py` | Legacy-style SOAP 1.1 service |
| `call_soap.py` | zeep client |
| `mapping/` | Package marker |
| `data/` | Nightly open-items extract (sample) |
| `map_for_ai.py` | End-to-end demo |
| `tests/` | Test import paths |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "SAP, Salesforce and ServiceNow APIs: Catalogs, OData, Webhooks"
- Basic XML

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Start the SOAP service.
2. Open the WSDL in the browser.
3. Call it with zeep; call it with an unknown customer.
4. Read the mapper and the batch layout.
5. Run `python map_for_ai.py` and `pytest -q`.

## Expected output
```
MAPPED: {"customer_id":"1000101","sap_business_partner":"1000101","name":"Acme Retail (sample)","status":"on credit hold","credit_limit":"40000.00","balance":"43850.00","customer_since":"2023-11-20"}
OPEN INVOICES: [{'invoice': 'INV0090877', 'due': '2026-09-30', 'amount': '22000.00', 'state': 'disputed', 'days_overdue': 61}] ...

AI CONTEXT:
Customer Acme Retail (sample) (legacy id 1000101, SAP BP 1000101) is on credit hold.
Balance 43,850.00 of credit limit 40,000.00 (109% used).
3 open invoices, 2 overdue (oldest 61 days).
- INV0090877 due 2026-09-30 amount 22,000.00 disputed
- INV0090954 due 2026-10-31 amount 15,000.00 open
- INV0091012 due 2026-11-30 amount 6,850.00 open
Source: LegacyAR SOAP GetCustomer + GetOpenItems, read 2026-11-30

BATCH FILE: 5 rows read, 2 rejected, trailer says 7
  reject line 7: non-numeric amount or date
  reject line 8: length 38 != 44
```

## Troubleshooting
- zeep: 'No visible operations' -> Check the binding and portType names match in the WSDL
- Amounts 100 times too big -> The field has implied decimals: use money(text, decimals=2)
- A batch row silently missing -> Never skip bad rows without a reject record; compare rows + rejects with the trailer count

## Try it yourself
- Add a GetPayments operation to the WSDL and the server, then call it with zeep.
- Add an EBCDIC check: what changes if the file came from a mainframe? (see the lecture "Data Archaeology: Schemas, Copybooks and Batch Jobs")

## What this lab covers
Work with the interfaces old systems really have: a SOAP service and a fixed-width batch file, and turn their data into something an AI app can trust.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Start the service
2. Call and map (second terminal)
3. Tests

See `CHANGES.md` for what was corrected compared with the first version of these files.
