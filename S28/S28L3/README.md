# SAP, Salesforce and ServiceNow APIs: Catalogs, OData, Webhooks: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match SAP Business Accelerator Hub, Salesforce and ServiceNow as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Call three enterprise systems through their real API styles (OData V2, REST + SOQL, Table API) and receive their events safely.

## What's inside
| Folder / file | What it is |
|---|---|
| `mocks/` | Local stand-ins for the SAP sandbox, a Salesforce org and a ServiceNow instance |
| `clients/` | One small client per system |
| `explore.py` | Calls all three and prints a summary |
| `webhooks/` | Signed webhook receiver |
| `catalog/` | API catalog of eight enterprise systems |
| `tests/` | Tests |
| `.env.example` | Placeholders for real systems |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Cloud Accounts with Budgets, and ServiceNow, SAP, Salesforce Sandboxes" (local mock ServiceNow), "Async I/O Done Right and a Practical Complexity Refresh" (HTTP clients)
- Optional: a free SAP account for the Business Accelerator Hub, a Salesforce Developer Edition org

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Leave `.env` absent to use the local mocks. For the real SAP sandbox, copy `.env.example` to `.env` and fill in only the SAP lines.

## Steps (same order as the video)
1. Open the API catalog and compare the eight systems.
2. Start the mocks with `python run_mocks.py`.
3. Call SAP without a key, then run `python explore.py sap`.
4. Run `python explore.py salesforce` and `python explore.py servicenow`.
5. Read the webhook receiver and run `pytest -q`.

## Expected output
```
SAP S/4HANA Cloud  API_BUSINESS_PARTNER / A_BusinessPartner ($top=3)
  1000100  PaddyMaddy Retail (sample)     industry=RETL
  1000101  Acme Retail (sample)           industry=RETL
  1000102  Nordic Parts (sample)          industry=MANU
SAP S/4HANA Cloud  API_SALES_ORDER_SRV / A_SalesOrder  $filter=TotalCreditCheckStatus eq 'B'
  4000002  sold-to 1000101   48200.00 USD  delivery 2026-12-05
  4000004  sold-to 1000100   12000.00 USD  delivery 2026-12-12

Salesforce REST  latest version 68.0  SOQL on Account
  001PM000000AbCeYAK  Acme Retail (sample)           SAP BP 1000101  rating=Warm
  001PM000000AbCfYAK  Nordic Parts (sample)          SAP BP 1000102  rating=Cold
  001PM000000AbCdYAK  PaddyMaddy Retail (sample)     SAP BP 1000100  rating=Hot

ServiceNow Table API  incident  sysparm_query=priority=1 then priority=2 (ORDERBYnumber)
  INC0010004  P1  Laptop battery swelling
  INC0010001  P2  Payroll export job failed overnight
  INC0010002  P2  VPN drops every 10 minutes for the Austin office
```

## Troubleshooting
- 401 from SAP -> The sandbox needs the APIKey header; get the key from 'Show API Key' on api.sap.com (the mock accepts any key)
- Salesforce 'invalid_client' -> Enable the client credentials flow on the External Client App and set a run-as user; use your My Domain URL, not login.salesforce.com
- Address already in use -> Another program uses 8081-8083: `MOCK_BASE_PORT=9081 python run_mocks.py` and point .env at the new ports

## Try it yourself
- Add $select=BusinessPartner,Industry to the SAP call and compare the payload size.
- Write a SOQL query for open High-priority cases.
- Send a webhook with a timestamp 10 minutes old and watch it fail.

## What this lab covers
Call three enterprise systems through their real API styles (OData V2, REST + SOQL, Table API) and receive their events safely.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Start the local systems
2. Explore (second terminal)
3. Real SAP sandbox (your key in .env)
4. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
