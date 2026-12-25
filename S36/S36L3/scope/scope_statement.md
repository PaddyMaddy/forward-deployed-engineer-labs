# Scope statement: ClaimPilot PoC and pilot (v1.0, Dec 16, 2026)

Owner: Paddy (Lead FDE, PaddyMaddy)

## In scope
- Reimbursement claim intake from the claims mailbox and mailroom scans (UC01-UC07).
- Review workbench for intake reviewers; operations dashboard.
- Integrations: Microsoft Graph (mailbox), PolicyAdmin REST, CoreClaims `ClaimRegistration` SOAP, ServiceNow incidents.
- Pilot users: Denver and Austin intake teams (16 assistants, 2 team leads).

## Out of scope
Claims adjudication and settlement, ICD-10 coding (UC08), fraud scoring (UC09), automatic settlement (UC10), claimant
portal, prior authorization (separate opportunity), changes inside CoreClaims.

## High-level requirements
1. Read every attachment of a claim and extract the 38 intake fields with a confidence score and source page.
2. Apply the business rules (completeness, policy, duplicates, amount thresholds, employer riders) as versioned, testable rules.
3. Register validated claims in CoreClaims and email the claimant the claim number.
4. Send doubtful claims to reviewers with the document page beside each doubtful field.
5. Keep a complete audit trail and an operations dashboard.

## Assumptions (also in the RAID log as A-xx)
See RAID A-01..A-05.

## Constraints
- PHI stored and processed only in US regions under BAAs (HIPAA, CMH policy, sample); Azure East US.
- No changes inside CoreClaims before the Mar 15, 2027 release window; use the existing SOAP service.
- Go-live not in the last five working days of a month (month-end freeze).
- Budget ceiling for the engagement approved by Avery Collins (sample): see the business case.
