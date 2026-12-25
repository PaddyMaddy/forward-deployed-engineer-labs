"""Create the sample invoices in data/invoices/ (PaddyMaddy is the buyer; suppliers are sample companies).

python scripts/make_samples.py
INV-2026-0418  clean digital invoice, matches PO 4500000123
INV-2026-0419  digital invoice whose total does not add up (validation error)
BC-77812       digital invoice from another supplier with no PO number (needs a human)
SCAN-0420      a "scanned" page: no text layer, so it goes to Document AI
"""
from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

OUT = Path(__file__).resolve().parents[1] / "data" / "invoices"

SUPPLIERS = {
    "summit": ("Summit Office Supplies (sample)", "84-2718465", "100 Sample Way, Suite 300, Denver, CO 80202"),
    "bluecrest": ("Bluecrest IT Services (sample)", "91-4820536", "200 Sample Ave, Suite 410, Seattle, WA 98101"),
}


def invoice(fname, supplier, number, date, po, items, tax_rate=0.0825, total_override=None, text_layer=True):
    """tax_rate 0.0825: sample combined sales tax rate for the Austin, TX ship-to address."""
    name, ein, addr = SUPPLIERS[supplier]
    pdf = FPDF(format="Letter")
    pdf.add_page()
    if not text_layer:
        # A scanned page has pixels, not text: we draw shapes only, so there is nothing to extract.
        pdf.set_fill_color(235, 235, 235)
        for y in range(20, 260, 12):
            pdf.rect(15, y, 180 - (y % 5) * 10, 6, style="F")
        pdf.output(str(OUT / fname))
        return
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, name, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, addr, new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, f"EIN: {ein}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "INVOICE", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    for label, value in [("Invoice No", number), ("Invoice Date", date), ("PO Number", po or ""),
                         ("Bill To", "PaddyMaddy, 500 Sample St, Austin, TX 78701")]:
        pdf.cell(40, 6, label + ":")
        pdf.cell(0, 6, value, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "B", 10)
    for w, h in [(90, "Description"), (25, "Qty"), (35, "Unit Price"), (35, "Amount")]:
        pdf.cell(w, 7, h, border=1)
    pdf.ln()
    pdf.set_font("Helvetica", "", 10)
    sub = 0.0
    for desc, qty, price in items:
        amt = qty * price
        sub += amt
        for w, v in [(90, desc), (25, str(qty)), (35, f"{price:,.2f}"), (35, f"{amt:,.2f}")]:
            pdf.cell(w, 7, v, border=1)
        pdf.ln()
    tax = round(sub * tax_rate, 2)
    total = total_override if total_override is not None else sub + tax
    pdf.ln(2)
    for label, v in [("Subtotal", sub), (f"Tax ({tax_rate * 100:g}%)", tax), ("Total", total)]:
        pdf.cell(150, 7, label, align="R")
        pdf.cell(35, 7, f"{v:,.2f}", new_x="LMARGIN", new_y="NEXT")
    pdf.output(str(OUT / fname))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    invoice("INV-2026-0418.pdf", "summit", "INV-2026-0418", "2026-11-20", "4500000123",
            [("Letter copy paper, case of 10 reams", 40, 52.00), ("Whiteboard markers, box of 10", 12, 15.00)])
    invoice("INV-2026-0419.pdf", "summit", "INV-2026-0419", "2026-11-22", "4500000123",
            [("Letter copy paper, case of 10 reams", 10, 52.00)], total_override=590.00)
    invoice("BC-77812.pdf", "bluecrest", "BC-77812", "2026-11-25", None,
            [("Laptop imaging service", 15, 40.00), ("On-site support day", 2, 1200.00)])
    invoice("SCAN-0420.pdf", "summit", "SCAN-0420", "2026-11-26", "4500000124", [], text_layer=False)
    print("\n".join(sorted(p.name for p in OUT.glob("*.pdf"))))


if __name__ == "__main__":
    main()
