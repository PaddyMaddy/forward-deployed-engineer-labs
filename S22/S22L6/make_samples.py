"""Create the sample document images used in this section (PaddyMaddy sample data, no real people or companies).
python make_samples.py   -> data/images/*.png"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).parent / "data" / "images"
FONT_FILES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"]


def font(size, bold=False):
    for f in FONT_FILES:
        f = f.replace("DejaVuSans.ttf", "DejaVuSans-Bold.ttf") if bold else f
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default(size=size)


def invoice(path, rows, number="PM-INV-2041"):
    im = Image.new("RGB", (1240, 1000), "white")
    d = ImageDraw.Draw(im)
    d.text((60, 50), "PaddyMaddy", font=font(44, True), fill="#1f3a93")
    d.text((60, 110), "www.paddymaddy.com  |  billing@paddymaddy.com", font=font(22), fill="#444")
    d.text((860, 55), "INVOICE", font=font(36, True), fill="black")
    d.text((820, 110), f"Invoice no: {number}", font=font(24), fill="black")
    d.text((820, 145), "Date: 11/18/2026", font=font(24), fill="black")
    d.text((820, 180), "Due: 12/18/2026", font=font(24), fill="black")
    d.text((60, 200), "Bill to: Acme Retail (sample)", font=font(26, True), fill="black")
    d.text((60, 240), "PO number: PO-2026-0007", font=font(24), fill="black")
    cols = [60, 620, 760, 960]
    y = 320
    d.rectangle([50, y - 10, 1190, y + 40], fill="#e8ecf7")
    for x, h in zip(cols, ["Description", "Qty", "Unit price", "Amount"]):
        d.text((x, y), h, font=font(24, True), fill="black")
    for desc, qty, unit in rows:
        y += 60
        d.text((cols[0], y), desc, font=font(24), fill="black")
        d.text((cols[1], y), str(qty), font=font(24), fill="black")
        d.text((cols[2], y), f"{unit:,.2f}", font=font(24), fill="black")
        d.text((cols[3], y), f"{qty * unit:,.2f}", font=font(24), fill="black")
        d.line([50, y + 45, 1190, y + 45], fill="#ccc", width=1)
    sub = sum(q * u for _, q, u in rows)
    y += 90
    for label, val in [("Subtotal", sub), ("Sales tax 8.25%", sub * 0.0825), ("Total USD", sub * 1.0825)]:
        d.text((760, y), label, font=font(24, label == "Total USD"), fill="black")
        d.text((960, y), f"{val:,.2f}", font=font(24, label == "Total USD"), fill="black")
        y += 45
    d.text((60, 920), "Sample document for training. Not a real invoice. Sample sales tax rate.", font=font(20), fill="#888")
    im.save(path)
    return im


def receipt(path):
    im = Image.new("RGB", (600, 820), "white")
    d = ImageDraw.Draw(im)
    lines = [("Hill View Cafe (sample)", 30, True), ("Austin, TX", 22, False), ("Receipt #4471   11/20/2026 1:42 PM", 22, False), ("", 10, False),
             ("2 x Turkey sandwich    23.00", 24, False), ("1 x Iced tea            3.50", 24, False), ("1 x Coffee              3.25", 24, False),
             ("", 10, False), ("TOTAL USD              29.75", 26, True), ("Paid by card ****1234", 22, False), ("Thank you!", 24, False)]
    y = 40
    for text, size, bold in lines:
        d.text((40, y), text, font=font(size, bold), fill="black")
        y += size + 22
    im.save(path)


def shipping_label(path):
    im = Image.new("RGB", (900, 600), "white")
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 880, 580], outline="black", width=4)
    d.text((50, 45), "SHIP TO", font=font(26, True), fill="black")
    for i, t in enumerate(["Summit Parts (sample)", "Receiving dock 3", "1200 Example Ave", "Denver, CO 80202"]):
        d.text((50, 90 + i * 40, ), t, font=font(28), fill="black")
    d.text((50, 300), "FROM: PaddyMaddy Warehouse, Austin, TX", font=font(24), fill="black")
    d.text((50, 360), "Order SO-1006   Weight 4.2 kg   Parcel 1 of 1", font=font(24), fill="black")
    for x in range(50, 850, 9):
        d.rectangle([x, 450, x + (3 if x % 2 else 5), 540], fill="black")
    im.save(path)


def error_screenshot(path):
    im = Image.new("RGB", (1000, 560), "#2b2b2b")
    d = ImageDraw.Draw(im)
    d.rectangle([150, 100, 850, 460], fill="#f3f3f3", outline="#999")
    d.rectangle([150, 100, 850, 150], fill="#1f3a93")
    d.text((170, 112), "PaddyMaddy Connect", font=font(24, True), fill="white")
    d.ellipse([180, 190, 240, 250], fill="#d93025")
    d.text((203, 198), "!", font=font(36, True), fill="white")
    d.text((270, 190), "Error 809", font=font(30, True), fill="black")
    for i, t in enumerate(["The network connection between your computer", "and the VPN server could not be established.",
                           "Profile: PaddyMaddy-UDP   Server: vpn.paddymaddy.com"]):
        d.text((270, 240 + i * 34), t, font=font(22), fill="#222")
    d.rectangle([700, 400, 820, 440], fill="#1f3a93")
    d.text((735, 406), "Close", font=font(22), fill="white")
    im.save(path)


def poor_scan(src, path):
    im = Image.open(src).convert("L").rotate(1.5, expand=True, fillcolor=255).filter(ImageFilter.GaussianBlur(1.6))
    im = im.resize((im.width * 2 // 5, im.height * 2 // 5))
    im.save(path)


ROWS = [("Developer laptop 16-inch", 2, 3200.0), ("27-inch monitor", 4, 380.0), ("Docking station", 2, 260.0)]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    invoice(OUT / "invoice_pm-inv-2041.png", ROWS)
    # poor_scan(OUT / "invoice_pm-inv-2041.png", OUT / "invoice_pm-inv-2041_scan.png")
    # receipt(OUT / "receipt_cafe.png")
    # shipping_label(OUT / "shipping_label_so-1006.png")
    error_screenshot(OUT / "error_809_screenshot.png")
    for p in sorted(OUT.glob("*.png")):
        print(f"{p.name:<34} {Image.open(p).size}  {p.stat().st_size // 1024} KB")
