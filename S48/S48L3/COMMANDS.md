# Exception Handling, Audit and Before-vs-After Measurement: Commands

Every command shown in the video, in order. Run them from the project folder (`final` in these exercise files): it holds app, sap_mock and measure.
Windows PowerShell first; the bash form (macOS / Linux) follows each block.

## 1. Setup

```powershell
cd final
uv venv; .venv\Scripts\activate
uv pip install -r requirements.txt
python scripts/make_samples.py
```

```bash
cd final
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt
python scripts/make_samples.py
```

The stand-in's local sample login is read from an environment variable, so it never appears in your commands or on screen. Set it once per terminal (the value is the stand-in's own local default):

```powershell
$env:SAP_PASSWORD = "change-me-locally"
```

```bash
export SAP_PASSWORD="change-me-locally"
```

## 2. Run (optional: the API against the stand-in over HTTP)

```powershell
uvicorn sap_mock.mock_sap:app --port 8082
# in a second terminal (SAP_BASE_URL defaults to http://127.0.0.1:8082)
uvicorn app.api:app --port 8000
# in a third terminal
curl.exe localhost:8000/exceptions
curl.exe localhost:8000/audit/verify
```

```bash
uvicorn sap_mock.mock_sap:app --port 8082
SAP_BASE_URL=http://127.0.0.1:8082 uvicorn app.api:app --port 8000
curl localhost:8000/exceptions
curl localhost:8000/audit/verify
```

## 3. Outages, dead letter and audit (one Python session)

The stand-in keeps its failure switch in memory, so the API and the stand-in run together in one session. Start `python` in the `final` folder and enter:

```python
import os
from pathlib import Path
from fastapi.testclient import TestClient
from app.api import create_app
from app.audit import AuditLog
from app.sap_client import SapClient
from app.store import Queue
from sap_mock import mock_sap

sap = TestClient(mock_sap.app, base_url="http://sap.local")
sap.auth = ("ap.bot", os.environ["SAP_PASSWORD"])               # the stand-in's local sample login, from part 1
log = Path("audit/session-audit.jsonl")
log.parent.mkdir(exist_ok=True)
log.unlink(missing_ok=True)
api = TestClient(create_app(sap=SapClient(sap), queue=Queue(), inbox=Path("inbox"), audit=AuditLog(log)))
me = {"X-Reviewer": "engagement-lead@example.com"}

def upload(name):
    return api.post("/invoices", files={"file": (name, open(f"data/invoices/{name}", "rb"), "application/pdf")}).json()

mock_sap.STATE["fail_next"] = 2                                 # a short outage: two failed calls, then posted
upload("INV-2026-0418.pdf")
[r["event"] for r in AuditLog(log).records()]                   # received, retry, retry, posted
upload("INV-2026-0419.pdf")                                     # the wrong total goes to ap-data
api.get("/exceptions").json()
api.put("/invoices/2/fields", headers=me, json={"fields": {"total": "562.90"}}).json()
mock_sap.STATE["fail_next"] = 3                                 # a long outage: parked in the dead-letter queue
r = api.post("/invoices/2/approve", headers=me); r.status_code, r.json()
api.get("/invoices/2").json()["status"], api.get("/exceptions").json()
api.post("/dead-letter/replay", headers=me).json()
api.get("/invoices/2").json()["sap_document"]
api.get("/audit/verify").json()
AuditLog(log).records()[10]                                     # record 11: the routed event for the dead letter
```

Now open `audit/session-audit.jsonl` in the editor, change record 7 (the correction) from 562.90 to 5629.00, save, and go on in the same session:

```python
api.get("/audit/verify").json()
upload("INV-2026-0418.pdf")                                     # a duplicate
exit()
```

## 4. Pilot and report

```powershell
python measure/run_pilot.py
python measure/before_after.py
```

(bash: the same two lines.)

## 5. Tests

```powershell
pytest -q
```

(bash: the same line.)
