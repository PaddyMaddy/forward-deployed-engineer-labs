# CBTRN02C: daily transaction posting (draft written by a coding agent, to be verified)

> Produced by asking a coding agent the prompt in `prompts/explain_program.md` (the
> agent's answer is reproduced here so everyone checks the same draft). Every bullet must cite lines.

## What it does
- Reads the daily transaction file and counts each record in `WS-TRANSACTION-COUNT` [CBTRN02C.cbl:202-206]
- Validates every transaction with `1500-VALIDATE-TRAN`; valid ones are posted with `2000-POST-TRANSACTION`, invalid ones are written to the rejects file with `2500-WRITE-REJECT-REC` [CBTRN02C.cbl:210-215]
- Ends with return code 4 when at least one transaction was rejected (`MOVE 4 TO RETURN-CODE`) [CBTRN02C.cbl:229-231]

## Business rules
- Rejects with reason 100 'INVALID CARD NUMBER FOUND' when the card is not in the cross-reference file [CBTRN02C.cbl:383-387]
- Rejects with reason 101 'ACCOUNT RECORD NOT FOUND' when the account is missing [CBTRN02C.cbl:395-399]
- Rejects with reason 102 'OVERLIMIT TRANSACTION' when `ACCT-CREDIT-LIMIT` is lower than the cycle credit minus cycle debit plus the amount (`WS-TEMP-BAL`) [CBTRN02C.cbl:403-412]
- Rejects with reason 103 'TRANSACTION RECEIVED AFTER ACCT EXPIRATION' when the transaction date is after `ACCT-EXPIRAION-DATE` [CBTRN02C.cbl:414-419]
- Rejects with reason 104 'DUPLICATE TRANSACTION ID' when the transaction id already exists in the transaction file [CBTRN02C.cbl:424-444]

## Posting
- Adds the amount to `ACCT-CURR-BAL` and to `ACCT-CURR-CYC-CREDIT` for amounts of zero or more, otherwise to `ACCT-CURR-CYC-DEBIT` [CBTRN02C.cbl:547-551]
- Creates the category balance record when it does not exist yet ('Y' in `WS-CREATE-TRANCAT-REC`) [CBTRN02C.cbl:473-478]
