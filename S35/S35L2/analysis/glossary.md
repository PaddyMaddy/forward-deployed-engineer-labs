# Domain glossary (generated from nouns.csv and verbs.csv)

| Term | Meaning | System of record | Owner | Verbs |
|---|---|---|---|---|
| Claim | A hospital's bill for one inpatient stay of one member (UB-04 form) | CoreClaims | Claims operations | approve high value, check completeness, check duplicate, correct, key, receive, register |
| Claim form | Form signed by the member with policy and bank details | Claims mailbox / shared drive | Claims operations | download and rename, key, match member, receive |
| Itemized bill | Hospital's itemized bill with NPI and patient control number | Claims mailbox / shared drive | Claims operations | check completeness, download and rename, key, match member, receive, reject provisional |
| Estimate statement | Statement marked "estimate" or "this is not a bill"; not accepted as a claim | Claims mailbox / shared drive | Claims operations | reject provisional |
| Discharge summary | Doctor's summary of diagnosis and treatment | Claims mailbox / shared drive | Claims adjudication | download and rename |
| Pharmacy bill | Separately billed medicines outside the hospital bill | Claims mailbox / shared drive | Claims operations | download and rename |
| Medical records | Full records required for claims above $100 | 000 | Claims mailbox / shared drive | check completeness |
| Assignment of benefits form | Patient's signed assignment of benefits to the provider | Claims mailbox / shared drive | Claims operations | check completeness |
| Policy | The member's plan with its coverage dates | PolicyAdmin | Underwriting | apply rider, look up |
| Employer rider | Employer-specific change to a group plan (for example out-of-network coverage) | PolicyAdmin (PDF attachment) | Underwriting | apply rider |
| Member | An insured person on a policy (member id + date of birth) | PolicyAdmin | Underwriting | check duplicate, look up, match member |
| Accumulators | Deductible and out-of-pocket amounts met in the plan year | PolicyAdmin | Benefits configuration | look up |
| Deficiency letter | Email asking the claimant for missing documents | Claims mailbox (sent items) | Claims operations | send |
| Claim number | CoreClaims number given at registration | CoreClaims | Claims operations | record, register |
| Intake register | Excel tracker of claims received and registered | Excel on file share (not a system of record) | Claims operations | record |
| Repeat sender | A billing service that submits claims for many providers | Personal spreadsheet (shadow IT) | Claims operations | check duplicate |
