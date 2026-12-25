"""Human review: show what the pipeline flagged, apply a reviewer's corrections, re-run the checks, record who decided.
python review.py out/invoice_pm-inv-2041_scan.json
python review.py out/invoice_pm-inv-2041_scan.json --by Maddy --set invoice_number=PM-INV-2041 --set tax=696.30"""
import json

TAX_RATE = 0.0825        # sample sales tax rate on the sample invoice
import sys
from datetime import datetime
from pathlib import Path


def num(s):
    try:
        return float(s.replace(",", "")) if s else None
    except ValueError:          # an OCR misread such as '9.136.30' is not a number: the reviewer must correct it
        return None


def recheck(fields: dict) -> list[str]:
    sub, tax, total = (num(fields.get(k)) for k in ("subtotal", "tax", "total"))
    problems = [k for k in ("invoice_number", "invoice_date", "po_number", "subtotal", "tax", "total") if not fields.get(k)]
    problems += [k for k, v in (("subtotal", sub), ("tax", tax), ("total", total)) if fields.get(k) and v is None]
    if not problems and (abs(sub * TAX_RATE - tax) > 0.01 or abs(sub + tax - total) > 0.01):
        problems.append("totals do not add up")
    return problems


def review(result_file: str, corrections: dict, by: str) -> dict:
    res = json.loads(Path(result_file).read_text())
    fields = {f["name"]: f["value"] for f in res["fields"]}
    fields.update(corrections)
    problems = recheck(fields)
    decision = {"file": res["file"], "reviewed_by": by, "at": datetime.now().isoformat(timespec="seconds"),
                "corrections": corrections, "fields": fields, "status": "approved" if not problems else "still open", "problems": problems}
    Path("out", Path(result_file).stem + "_decision.json").write_text(json.dumps(decision, indent=1))
    return decision


if __name__ == "__main__":
    path = sys.argv[1]
    sets = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a and not a.startswith("--"))
    by = sys.argv[sys.argv.index("--by") + 1] if "--by" in sys.argv else "reviewer"
    if not sets:
        for r in json.loads(Path(path).read_text())["review"]:
            print(f"TO REVIEW {r['name']:<15} value={r.get('value')!r:<16} reason: {r['reason']}")
    else:
        d = review(path, sets, by)
        print(f"{d['status'].upper()} by {d['reviewed_by']}: corrected {list(sets)}; problems left: {d['problems'] or 'none'}")
