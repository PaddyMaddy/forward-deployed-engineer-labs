"""Pilot batch: 40 sample invoices through the real API + mock SAP, with a scripted reviewer. Writes audit/pilot-audit.jsonl.

python measure/run_pilot.py
Mix (sample): 28 clean, 4 wrong totals, 3 non-PO, 2 price variances, 2 duplicates, 1 scan; one 2-call SAP outage.
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import make_samples as ms  # noqa: E402

from app.api import create_app  # noqa: E402
from app.audit import AuditLog  # noqa: E402
from app.sap_client import SapClient  # noqa: E402
from app.store import Queue  # noqa: E402
from sap_mock import mock_sap  # noqa: E402

REVIEWER = {"X-Reviewer": "maddy@paddymaddy.com"}


def make_batch(folder: Path) -> list[str]:
    ms.OUT = folder
    folder.mkdir(parents=True, exist_ok=True)
    names = []
    for i in range(28):
        n = f"PIL-{i + 1:04d}"
        ms.invoice(n + ".pdf", "summit", n, "2026-11-2" + str(i % 8), "4500000123", [("Letter copy paper, case of 10 reams", 1 + i % 5, 52.00)])
        names.append(n + ".pdf")
    for i in range(4):
        n = f"PIL-T{i + 1:03d}"
        ms.invoice(n + ".pdf", "summit", n, "2026-11-21", "4500000123", [("Whiteboard markers, box of 10", 4, 15.00)], total_override=75.00)
        names.append(n + ".pdf")
    for i in range(3):
        n = f"BC-{77900 + i}"
        ms.invoice(n + ".pdf", "bluecrest", n, "2026-11-24", None, [("On-site support day", 1, 1200.00)])
        names.append(n + ".pdf")
    for i in range(2):
        n = f"PIL-P{i + 1:03d}"
        ms.invoice(n + ".pdf", "summit", n, "2026-11-23", "4500000123", [("Letter copy paper, case of 10 reams", 5, 55.00)])
        names.append(n + ".pdf")
    names += ["PIL-0003.pdf", "PIL-0011.pdf"]                    # the supplier sent these two again
    shutil.copy(ROOT / "data" / "invoices" / "SCAN-0420.pdf", folder / "SCAN-0420.pdf")
    names.append("SCAN-0420.pdf")
    return names


def main(audit_path: Path = ROOT / "audit" / "pilot-audit.jsonl") -> Path:
    if not (ROOT / "data" / "invoices" / "SCAN-0420.pdf").exists():
        ms.main()
    mock_sap.reset()
    audit_path.unlink(missing_ok=True)
    work = Path(tempfile.mkdtemp(prefix="pilot_"))
    names = make_batch(work / "batch")
    sap = TestClient(mock_sap.app, base_url="http://sap.local")
    sap.auth = ("ap.bot", "change-me-locally")
    app = create_app(sap=SapClient(sap), queue=Queue(), inbox=work / "inbox", audit=AuditLog(audit_path), sleep=lambda s: None)
    with TestClient(app) as c:
        for i, name in enumerate(names):
            if i == 5:
                mock_sap.STATE["fail_next"] = 2                       # a short SAP outage
            with open(work / "batch" / name, "rb") as fh:
                r = c.post("/invoices", files={"file": (name, fh, "application/pdf")}).json()
            if r["status"] != "review":
                continue
            q = r["queue"]
            if q == "ap-data" and name.startswith("PIL-T"):            # reviewer fixes the total from the PDF
                c.put(f"/invoices/{r['id']}/fields", headers=REVIEWER, json={"fields": {"total": "64.95"}})
                c.post(f"/invoices/{r['id']}/approve", headers=REVIEWER)
            elif q == "ap-data" and name.startswith("SCAN"):             # reviewer confirms the low-confidence fields
                c.put(f"/invoices/{r['id']}/fields", headers=REVIEWER,
                      json={"fields": {"po_number": "4500000124", "total": "1688.70", "supplier_ein": "84-2718465"}})
                c.post(f"/invoices/{r['id']}/approve", headers=REVIEWER)
            else:                                                     # duplicates, non-PO, price variance: rejected / handed over
                c.post(f"/invoices/{r['id']}/reject", headers=REVIEWER, json={"reason": f"handed to {q}"})
    shutil.rmtree(work, ignore_errors=True)
    print(f"pilot: {len(names)} invoices -> {audit_path}")
    return audit_path


if __name__ == "__main__":
    main()
