"""python -m intake.cli data/claims/CP-001"""
import sys

from .graph import run

if __name__ == "__main__":
    for pack in sys.argv[1:]:
        r = run(pack)
        print(f"{pack}: {r.claim.policy_no} {r.claim.vehicle} loss {r.claim.loss_date} estimate ${r.claim.estimate_usd:,}")
        print(f"  damage: {[d['parts'] for d in r.damage]} | voice: {r.transcript[:70]}...")
        print(f"  findings: {[f'{x.clause} {x.effect}' for x in r.findings]}")
        print(f"  red flags: {r.red_flags or 'none'}")
        print(f"  ROUTE: {r.route.upper()}  payable estimate ${r.payable_estimate_usd:,}  because {r.reasons}")
