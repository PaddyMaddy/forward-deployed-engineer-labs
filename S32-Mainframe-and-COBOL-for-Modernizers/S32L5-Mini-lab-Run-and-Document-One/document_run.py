"""Write the run documentation for CBACT04C (INTCALC): purpose, job step and datasets, run evidence, verified rules,
findings and open questions. Every statement comes from the JCL, the source, the run output or the verifier.

    python document_run.py        -> out/CBACT04C_run_documentation.md
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import verify_interest
from archaeology.jcl import lineage

CD, W, OUT = Path("carddemo/app"), Path("work"), Path("out")
NUL = bytes(1)                       # LOW-VALUES


def main() -> None:
    v = verify_interest.main()
    sysout = (W / "INTCALC.sysout.txt").read_text(errors="replace")
    src = (CD / "cbl" / "CBACT04C.cbl").read_text(encoding="latin-1").splitlines()
    find = lambda pat: next(i + 1 for i, l in enumerate(src) if re.search(pat, l))
    L = ["# CBACT04C (job INTCALC): interest calculation, run documentation", "",
         f"Prepared {date(2026, 11, 30)} from a GnuCOBOL 3.2 run of AWS CardDemo (commit 59cc6c2) on the course lab PC.", "",
         "## Purpose", "Reads every transaction-category balance, finds the interest rate for the account's disclosure group, writes one "
         "interest transaction per category and adds the total interest to the account (cycle totals reset).", "",
         "## Job step and datasets (from INTCALC.jcl and the program's OPEN statements)", "", "| DD | Dataset | Direction |", "|---|---|---|"]
    L += [f"| {r['dd']} | {r['dataset']} | {r['direction']} |" for r in lineage(CD / "jcl" / "INTCALC.jcl", CD / "cbl")]
    L += ["", "PARM='2022071800' is the run date; it becomes the first 10 characters of every generated TRAN-ID "
          f"(STRING PARM-DATE ... INTO TRAN-ID, line {find(r'STRING PARM-DATE')}).", "",
          "## Run evidence", "",
          f"- Return code: {re.search(r'RC=([+-]?\d+)', sysout).group(1) if re.search(r'RC=', sysout) else 'see SYSOUT'}",
          f"- Interest transactions written: {sum(1 for _ in verify_interest.rows(W / 'SYSTRAN.ps', 350, True))}",
          f"- SYSOUT message 'DISCLOSURE GROUP RECORD MISSING': {sysout.count('DISCLOSURE GROUP RECORD MISSING')} times", "",
          "## Rules verified by independent recomputation (verify_interest.py)", "",
          f"- Monthly interest = TRAN-CAT-BAL x DIS-INT-RATE / 1200, truncated (line {find(r'TRAN-CAT-BAL \* DIS-INT-RATE')}): "
          f"{len(v['expected'])} accounts, {len(v['diffs'])} differences.",
          f"- Fallback to the DEFAULT disclosure group when the account's group has no rate (line {find(r'MOVE .DEFAULT. TO')}): "
          f"{v['defaults']} category balances used it.",
          f"- Account update: balance + total interest, cycle credit and debit set to 0 (lines {find(r'ADD WS-TOTAL-INT')}-{find(r'ADD WS-TOTAL-INT') + 2}): "
          f"{v['accounts_ok']}/{v['accounts']} accounts as expected.", "",
          "## Findings", "",
          *([f"- BUG: account(s) {v['not_updated']} got interest transactions but their balance and cycle totals were NOT updated. "
             f"The last account's PERFORM 1050-UPDATE-ACCOUNT (line {find(r'^ {20}PERFORM 1050-UPDATE-ACCOUNT')}) sits in the ELSE of "
             "IF END-OF-FILE = 'N' inside PERFORM UNTIL END-OF-FILE = 'Y', so the loop ends before it runs. Keep this behaviour in a "
             "golden master until the business decides; fix it on purpose, not by accident during migration."] if v["not_updated"] else []),
          "- Every account in the sample data falls back to DEFAULT rates: ACCT-GROUP-ID is blank, and the value that looks like a "
          "group id sits where the copybook puts ACCT-ADDR-ZIP. Confirm the real layout before migrating this rule.",
          "- 1400-COMPUTE-FEES is called but empty: fees are not implemented in this sample.",
          f"- TRAN-DESC of the generated transactions is filled after the text with LOW-VALUES (X'00'), not spaces: "
          f"{sum(1 for x in verify_interest.rows(W / 'SYSTRAN.ps', 350, True) if NUL in x)} records. Downstream readers must strip them.", "",
          "## Open questions for the business", "", "- Is truncation (not rounding) of monthly interest intended?",
          "- Should a missing group rate fall back silently, or stop the run?"]
    OUT.mkdir(exist_ok=True)
    (OUT / "CBACT04C_run_documentation.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"written {OUT / 'CBACT04C_run_documentation.md'}")


if __name__ == "__main__":
    main()
