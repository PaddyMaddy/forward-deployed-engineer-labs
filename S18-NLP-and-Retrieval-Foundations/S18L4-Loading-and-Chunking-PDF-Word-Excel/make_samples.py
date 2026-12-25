"""Create the four sample documents used in the demo (PaddyMaddy sample content):
data/it_policy.pdf (2 pages), data/onboarding_guide.docx, data/asset_register.xlsx. data/status_page.html is included as is.
The PDF is written by a tiny built-in PDF writer, so no extra library is needed to make it."""
from datetime import date
from pathlib import Path

from docx import Document
from openpyxl import Workbook

DATA = Path(__file__).parent / "data"

POLICY = [
    ["PaddyMaddy IT Security Policy (sample) - version 3, November 2026",
     "",
     "1. Passwords",
     "Passwords must have at least 14 characters. Use a passphrase of four or more random words.",
     "Never share your password. IT staff will never ask for it by phone, chat or email.",
     "Change a password at once if you think someone else knows it.",
     "",
     "2. Multi-factor authentication (MFA)",
     "MFA is required for email, VPN, ServiceNow and every cloud console.",
     "Use the authenticator app. SMS codes are allowed only as a temporary fallback.",
     "If you lose your phone, call the service desk to block your MFA registration.",
     "",
     "3. VPN",
     "Connect through the company VPN on any network outside a PaddyMaddy office.",
     "The VPN disconnects after 12 hours; sign in again to continue."],
    ["4. Laptops",
     "Laptops are encrypted with BitLocker or FileVault. Do not disable encryption.",
     "Lock your screen when you leave your desk (Windows key + L, or Control + Command + Q).",
     "A swelling or hot battery is a safety risk: stop using the laptop and report it at once.",
     "",
     "5. Reporting incidents",
     "Report a lost device, a suspicious email or a possible data leak within 1 hour.",
     "Use the Report Phishing button or create a priority 2 incident in ServiceNow.",
     "Out of hours, call the on-call number on the intranet.",
     "",
     "6. Exceptions",
     "Exceptions to this policy need written approval from the security team and expire after 90 days."],
]


def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def write_pdf(path: Path, pages: list[list[str]]) -> None:
    """Minimal valid PDF with real text (Helvetica), one content stream per page."""
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for lines in pages:
        body = "BT /F1 11 Tf 15 TL 60 790 Td " + " ".join(f"({_esc(l)}) Tj T*" for l in lines) + " ET"
        objs.append(f"<< /Length {len(body.encode('latin-1'))} >>\nstream\n{body}\nendstream")
        content_id = len(objs)
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents {content_id} 0 R /Resources << /Font << /F1 3 0 R >> >> >>")
        kids.append(f"{len(objs)} 0 R")
    objs[1] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(kids)} >>"
    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n{o}\nendobj\n".encode("latin-1")
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R /Info << /Title (PaddyMaddy IT Security Policy) >> >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(bytes(out))


def write_docx(path: Path) -> None:
    d = Document()
    d.add_heading("New joiner onboarding guide (sample)", 0)
    d.add_heading("Day 1", 1)
    d.add_paragraph("Collect your laptop and badge at reception from 9:00 AM. Your manager meets you at 10:00 AM.")
    d.add_heading("Accounts", 1)
    d.add_paragraph("Your email and ServiceNow accounts are ready on day 1. Set up MFA in the first hour.")
    d.add_heading("Requesting access", 2)
    d.add_paragraph("Request access to shared drives and dashboards in ServiceNow; the data owner approves within 2 working days.")
    d.add_heading("Laptop", 1)
    for b in ("Keep the laptop updated: restart at least once a week.", "Install software only from the Company Portal.", "Never disable encryption or the firewall."):
        d.add_paragraph(b, style="List Bullet")
    d.add_heading("Getting help", 1)
    t = d.add_table(rows=1, cols=3)
    t.rows[0].cells[0].text, t.rows[0].cells[1].text, t.rows[0].cells[2].text = "Need", "Where", "Hours"
    for row in (("IT problem", "ServiceNow portal or the service desk", "24x7"), ("HR question", "HR portal", "9 AM-6 PM"), ("Facilities", "Reception", "8 AM-8 PM")):
        c = t.add_row().cells
        for i, v in enumerate(row):
            c[i].text = v
    d.core_properties.author = "PaddyMaddy IT"
    d.save(path)


def write_xlsx(path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Assets"
    ws.append(["asset_id", "type", "model", "owner", "location", "purchased", "warranty_end"])
    rows = [("PM-LT-0101", "laptop", "Dell Latitude 7450", "Paddy", "Austin", date(2024, 3, 4), date(2027, 3, 3)),
            ("PM-LT-0102", "laptop", "Lenovo ThinkPad T14", "Maddy", "Denver", date(2023, 6, 19), date(2026, 6, 18)),
            ("PM-MN-0201", "monitor", "Dell P2725H", "Paddy", "Austin", date(2025, 1, 10), date(2028, 1, 9)),
            ("PM-PR-0301", "printer", "HP LaserJet Pro 4002", "Floor 2", "Denver", date(2022, 9, 1), date(2025, 8, 31))]
    for r in rows:
        ws.append(r)
    ws2 = wb.create_sheet("Contacts")
    ws2.append(["team", "email", "phone"])
    ws2.append(["Service desk", "servicedesk@paddymaddy.com", "+1-555-0100"])
    ws2.append(["Security", "security@paddymaddy.com", "+1-555-0101"])
    wb.save(path)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    write_pdf(DATA / "it_policy.pdf", POLICY)
    write_docx(DATA / "onboarding_guide.docx")
    write_xlsx(DATA / "asset_register.xlsx")
    for p in sorted(DATA.iterdir()):
        print(f"{p.name:<24} {p.stat().st_size:>7,} bytes")
