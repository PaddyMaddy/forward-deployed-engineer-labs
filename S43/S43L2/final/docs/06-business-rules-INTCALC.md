# Business rules: monthly interest (CardDemo CBACT04C, job INTCALC)

Extracted with a coding agent (prompts/business-rules-prompts.md), then checked line by line against
vendor/carddemo/app/cbl/CBACT04C.cbl and confirmed with the client's COBOL developer. Our GnuCOBOL rebuild
(INTCALC.cbl, built in the next lab) implements exactly these rules; the Python service must reproduce them.

| Id | Rule | CardDemo evidence | Confirmed |
|---|---|---|---|
| BR-1 | Monthly interest for one category balance = balance x annual rate / 1200. The result is stored in a 2-decimal field WITHOUT the ROUNDED phrase, so it is truncated toward zero (19.5369 -> 19.53; -1.3483 -> -1.34). | 1300-COMPUTE-INTEREST: `COMPUTE WS-MONTHLY-INT = ( TRAN-CAT-BAL * DIS-INT-RATE) / 1200`; WS-MONTHLY-INT PIC S9(09)V99 | Yes (Q-2 open: policy or accident?) |
| BR-2 | The rate is read by account group + transaction type + category. If there is no row for the group (file status 23), the DEFAULT group's row is used. No DEFAULT row = the job abends. | 1200-GET-INTEREST-RATE, 1200-A-GET-DEFAULT-INT-RATE | Yes |
| BR-3 | A rate of zero produces no interest transaction (promotional 0% groups). | `IF DIS-INT-RATE NOT = 0` in the main loop | Yes |
| BR-4 | Each non-zero-rate category writes one transaction: type 01, category 05, source "System", description "Int. for a/c <account>", id = run date (PARM) + 6-digit sequence. A tiny balance can produce an interest transaction of 0.00. | 1300-B-WRITE-TX | Yes (0.00 transactions: confirmed as current behavior) |
| BR-5 | After all categories of an account: current balance += total interest; cycle credit and cycle debit are set to zero. Accounts with no category balances are not touched. | 1050-UPDATE-ACCOUNT | Yes |
| BR-6 | Fees are not calculated (paragraph is a stub). | 1400-COMPUTE-FEES: "To be implemented" | Yes: out of scope |

## Not rules (implementation details we do not carry over)
- The account and cross-reference files are VSAM KSDS read by key; our rebuild reads sorted sequential files (same result).
- Transaction timestamps come from the clock (masked in comparisons).

## Open question for the COBOL developer
- In this version of CardDemo the loop ends before the last account in the file is rewritten, so its balance is not updated. Is that intended?

## Edge cases the tests must cover
Negative balance (credit), DEFAULT fallback, zero rate, tiny balance giving 0.00, orphan balance row with no account.
