# AS-IS intake: actors, systems, decisions, exceptions and handoffs

Map: `process/as_is_intake.bpmn` (open in bpmn.io or Camunda Modeler). Minutes are averages from the time-and-motion
sample (120 claims, Dec 8-9, 2026); see `baseline_report.md`.

## Actors
Hospital / billing service, intake specialist (40), intake team lead (3), claims examiner (85, downstream).

## Systems
Claims mailbox (Exchange Online), shared drive, PolicyAdmin, CoreClaims (green screen), intake register (Excel),
paper tray (high-value claims), personal spreadsheets (repeat senders).

## Decisions
| Gateway | Rule today | Written down? |
|---|---|---|
| All mandatory documents? | Printed checklist (2023) | Yes, but out of date (medical records) |
| Policy active and member found? | Assistant judgment on PolicyAdmin screen | Partly (SOP) |
| Above $200,000? | Team lead check before adjudication | No (tacit TK-3) |
| Keying error found? | Claims examiner notices | No |

## Exceptions
Estimate statements (TK-1), employer riders (TK-2), name variations (TK-4), duplicates via two channels (TK-6),
illegible scans, emails with claims for two members.

## Handoffs (each one is a wait)
| From | To | How | Typical wait |
|---|---|---|---|
| Claimant | Assistant | Mailbox, oldest first, no ownership | 0.5-2 days (backlog) |
| Assistant | Claimant | Deficiency email | 4-7 days for documents |
| Assistant | Team lead | Paper tray | 0.5 day |
| Intake specialist | Claims examiner | CoreClaims work queue | 1 day |
| Claims examiner | Intake specialist | Email back for rework | 1 day |

## Where the time goes (per claim)
Keying 5.5 min (39%), download and rename 2.4 min, completeness 1.8 min, policy lookup 1.6 min, duplicate check
1.4 min, deficiency email 0.8 min on average (3.0 min when one is needed), Excel register 0.6 min. The time-and-motion
sample had 27.5% incomplete claims; the larger turnaround sample (600 claims) shows 22.0%, which we use. Waiting time between handoffs is far larger than
touch time: the turnaround median is 2.6 business days for 14 minutes of work.
