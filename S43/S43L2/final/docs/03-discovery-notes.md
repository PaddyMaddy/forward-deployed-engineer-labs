# Discovery notes (synthesis after week 1)

Each fact has an id; "Source" says where it came from. Interviews are summarized, never quoted with names.

| Id | Fact | Source |
|---|---|---|
| F-1 | The nightly batch posts transactions (CBTRN02C), then calculates interest (CBACT04C via job INTCALC), then builds statements | Batch lead interview; JCL INTCALC, POSTTRAN, CREASTMT |
| F-2 | Interest is calculated per account, transaction type and category balance, using a rate from the "disclosure group" of the account | COBOL developer walkthrough; CBACT04C paragraphs 1200 and 1300 |
| F-3 | When an account's group has no rate row, the DEFAULT group is used | CBACT04C 1200-GET-INTEREST-RATE (status 23 -> DEFAULT) |
| F-4 | Interest = balance x rate / 1200; result stored without rounding | CBACT04C 1300-COMPUTE-INTEREST |
| F-5 | The fees step exists but is empty ("To be implemented") | CBACT04C 1400-COMPUTE-FEES |
| F-6 | Card-operations staff explain interest to customers from the statement and the transaction screen; about 20 minutes per question | Team lead interview |
| F-7 | Rate changes are made in the DISCGRP file by the batch team after a change request; last change took 7 weeks including testing | Batch lead, COBOL developer |
| F-8 | Batch failures are restarted from the failing step; nobody owns the interest job's run book | Batch lead |

## Pains, ranked by the client
1. Slow, risky interest-rule changes (F-7). 2. Staff time on interest questions (F-6). 3. Batch window pressure.

## Open questions (owner, due)
- Q-1 Are there accounts whose interest is adjusted by hand after the batch? (team lead, day 5)
- Q-2 Is truncation (no rounding) of interest a documented policy or an accident? (risk and compliance, day 6)
- Q-3 Which downstream systems read the TRANSACT file? (batch lead, day 5)
