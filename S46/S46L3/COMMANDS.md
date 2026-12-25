# Human Approval, Audit Trail and Simulating Read-Only Write Paths: Commands

Every command shown in the video, in order. Run them from the project folder (the `final` folder of these exercise files, where `agent`, `servers` and `tests` are).

Setup (once): `uv venv`, then `.venv\Scripts\activate` (Windows PowerShell) or `source .venv/bin/activate` (macOS / Linux); then `uv pip install -r requirements.txt`.

## 1. Approve in the terminal

Windows PowerShell:

```powershell
$env:ALLOW_WRITES="true"
python -m agent.approve_cli "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?" --yes
python -m agent.approve_cli "Add a note to INC0010002 that the network vendor has been contacted" --no
python -m agent.approve_cli "Order 5001: please unblock it, credit check cleared by finance" --yes --approver Paddy
```

macOS / Linux (bash):

```bash
export ALLOW_WRITES=true
python -m agent.approve_cli "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?" --yes
python -m agent.approve_cli "Add a note to INC0010002 that the network vendor has been contacted" --no
python -m agent.approve_cli "Order 5001: please unblock it, credit check cleared by finance" --yes --approver Paddy
```

## 2. Audit

```bash
python -m agent.audit verify
```

Expected: `OK: 8 entries, chain intact`. Run it before section 3: the live-mode run adds three more entries (proposal, decision, write).

## 3. Live mode against the read-only sandbox

Windows PowerShell:

```powershell
$env:SAP_WRITE_MODE="live"
python -m agent.approve_cli "Order 5001: please unblock it" --yes
Remove-Item Env:SAP_WRITE_MODE
```

macOS / Linux (bash):

```bash
SAP_WRITE_MODE=live python -m agent.approve_cli "Order 5001: please unblock it" --yes
```

## 4. Tests

```bash
pytest -q
```
