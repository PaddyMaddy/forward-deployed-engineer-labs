# Business-rule extraction with a coding agent (and how we checked it)

## Prompt
For app/cbl/CBACT04C.cbl list every business rule as: id, plain-English rule, paragraph, line numbers, data items.
Flag every arithmetic statement and say whether it rounds. Flag stubs and dead code. Answer in a markdown table.

## Review checklist (done by a person before docs/06 was written)
- [x] Each rule found in the cited paragraph (we opened the file at those lines)
- [x] COMPUTE statements: no ROUNDED phrase -> truncation (the agent first said "rounded to cents": corrected)
- [x] DEFAULT fallback confirmed in 1200-GET-INTEREST-RATE (status 23)
- [x] Stub 1400-COMPUTE-FEES noted
- [x] Questions for the client logged (Q-2)
