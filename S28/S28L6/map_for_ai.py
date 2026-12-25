"""End to end: call the SOAP service, map the answer, read the nightly batch file, print AI-ready context.

    python map_for_ai.py http://127.0.0.1:8085/ar?wsdl
"""
from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from call_soap import connect, fetch
from mapping.fixed_width import parse, trailer_count
from mapping.legacy_mapper import map_customer, to_ai_context

TODAY = date(2026, 11, 30)      # fixed so the output matches the video; use date.today() in real code
HERE = Path(__file__).parent


def main(wsdl: str) -> None:
    client = connect(wsdl)
    raw, items = fetch(client, "0001000101")
    cust = map_customer(raw, items, TODAY)
    print("MAPPED:", cust.model_dump_json(exclude={"open_invoices"}))
    print("OPEN INVOICES:", [i.model_dump(mode="json") for i in cust.open_invoices][:1], "...")
    print("\nAI CONTEXT:\n" + to_ai_context(cust, "LegacyAR SOAP GetCustomer + GetOpenItems, read 2026-11-30"))
    batch = parse(HERE / "data" / "AR_OPEN_ITEMS.DAT")
    print(f"\nBATCH FILE: {len(batch.rows)} rows read, {len(batch.rejects)} rejected, trailer says {trailer_count(HERE / 'data' / 'AR_OPEN_ITEMS.DAT')}")
    for n, _, why in batch.rejects:
        print(f"  reject line {n}: {why}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8085/ar?wsdl")
