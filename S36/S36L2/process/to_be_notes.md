# TO-BE intake with ClaimPilot: what changes, what stays human

Map: `process/to_be_intake.bpmn`. Compare with the AS-IS map (`as_is_intake.bpmn` in the lecture on the AS-IS map).

## Automation points
| Id | TO-BE task | Replaces (AS-IS) | Kind | Human control |
|---|---|---|---|---|
| A1 | Ingest, store and classify | Download and rename (2.4 min) | Integration + AI classification | Misclassified documents show in review |
| A2 | OCR and extract with confidence | Key 38 fields (5.5 min) | AI extraction | Low-confidence fields go to review |
| A3 | Policy lookup | PolicyAdmin lookup (1.6 min) | API call | A failed or unclear lookup goes to review |
| A4 | Rules | Printed checklist, tacit rules TK-1..TK-6 | Deterministic rules (ADR-0005) | Rule failures go to review |
| A5 | Deficiency email on day 0 | Deficiency email on day 2-3 | Template + rules | Templates approved by Alex Rivera (sample) |
| A6 | Register via SOAP | Green-screen keying + Excel register | Integration | Failures raise an incident that a person handles |
| A7 | Claim-number email | (none: status calls) | Template | Template approved by Alex Rivera (sample); replies go to the intake team |

## What stays human
- Reviewing doubtful claims (target 40% of claims, 7 min each instead of 14).
- Query and reject decisions; the $200,000 check moves from a paper tray into the review queue.
- Claims adjudication: unchanged.

## Removed
Intake register (Excel), printed checklist, paper tray, personal "repeat sender" spreadsheets (replaced by rule BR-09).

## Effort per claim (target)
60% straight-through at about 2 minutes of spot-checking per claim on a sample basis, 40% reviewed at 7 minutes:
0.6 x 2 + 0.4 x 7 = **4.0 minutes** on average (from 14.0).
