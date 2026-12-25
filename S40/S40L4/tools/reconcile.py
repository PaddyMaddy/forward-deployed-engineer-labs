"""reconcile.py: compare what ClaimPilot registered with what CoreClaims holds (by external reference).
Reports: missing in CoreClaims, unknown references, amount mismatches, duplicate claim numbers, manual claims.
Usage:  python tools/reconcile.py data/claimpilot_registered_2027-03-22.csv data/coreclaims_export_2027-03-22.csv"""
import csv
import sys
from collections import Counter
from decimal import Decimal


def reconcile(cp_path, cc_path):
    cp = {r["claim_id"]: r for r in csv.DictReader(open(cp_path, encoding="utf-8", newline=""))}
    cc_rows = list(csv.DictReader(open(cc_path, encoding="utf-8", newline="")))
    cc = {r["external_reference"]: r for r in cc_rows if r["external_reference"]}
    dup = [n for n, c in Counter(r["claim_no"] for r in cc_rows).items() if c > 1]
    return {"claimpilot": len(cp), "coreclaims_with_ref": len(cc), "manual_in_coreclaims": sum(1 for r in cc_rows if not r["external_reference"]),
            "missing_in_coreclaims": sorted(set(cp) - set(cc)), "unknown_in_coreclaims": sorted(set(cc) - set(cp)),
            "amount_mismatch": [(k, cp[k]["claimed_amount"], cc[k]["claimed_amount"]) for k in sorted(set(cp) & set(cc))
                                if Decimal(cp[k]["claimed_amount"]) != Decimal(cc[k]["claimed_amount"])],
            "duplicate_claim_numbers": dup}


if __name__ == "__main__":
    r = reconcile(sys.argv[1], sys.argv[2])
    print(f"ClaimPilot registered {r['claimpilot']}; CoreClaims has {r['coreclaims_with_ref']} with a ClaimPilot reference and {r['manual_in_coreclaims']} manual")
    print("missing in CoreClaims:", r["missing_in_coreclaims"] or "none")
    print("unknown references in CoreClaims:", r["unknown_in_coreclaims"] or "none")
    print("amount mismatches:", r["amount_mismatch"] or "none")
    print("duplicate claim numbers:", r["duplicate_claim_numbers"] or "none")
    ok = not (r["missing_in_coreclaims"] or r["unknown_in_coreclaims"] or r["amount_mismatch"] or r["duplicate_claim_numbers"])
    print("RECONCILED" if ok else "DIFFERENCES TO EXPLAIN")
