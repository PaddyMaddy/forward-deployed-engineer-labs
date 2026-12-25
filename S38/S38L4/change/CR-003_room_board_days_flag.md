# Change request CR-003: flag room and board days above the length of stay

| | |
|---|---|
| Raised by / on | Dr. Robin Hart (sample), Director of Claims Adjudication / Feb 5, 2027 (sprint 2 review, feedback FB-03) |
| Status | Pending decision (decision needed by Feb 10, 2027 to keep the UAT start) |
| Prepared by | Maddy (PaddyMaddy) |

## Request
When the room and board units on a UB-04 (revenue codes 0110-0219) are more than the days from admission to discharge,
and the hospital is paid per diem, mark the claim for the claims examiner so overpayments are not missed.

## Why it matters
Claims examiners check this by hand today; per diem terms are in the provider contracts (sample contract exhibit B).
Missing it means paying for days the member was not in the hospital.

## Impact analysis
| Area | Impact |
|---|---|
| Scope | New rule BR-15 (flag only, no decision; route unchanged); 2 new extracted fields: room_board_units, room_board_revenue_codes |
| Effort | 5 days (prompt + schema 1, rule + contract lookup 2, evals + tests 1.5, UAT cases 0.5) |
| Cost | $5,000 at the FDE day rate (5 x $1,000), or zero cost if it replaces work of equal size |
| Schedule | +2 business days to UAT start (Mar 1 -> Mar 3, 2027) if added; none if traded |
| Risk | Room and board lines are often split across pages: accuracy risk; covered by 30 extra golden cases |
| Eval | Golden set gets the two new fields; gate unchanged |

## Options
1. **Add now, with schedule impact:** UAT starts Mar 3; go-live date holds (buffer used).
2. **Trade:** add BR-15 and move FR-15 (reassign review tasks, 5 points) to phase 2: no schedule or cost impact.
3. **Defer to phase 2.**

## Recommendation
Option 2. FR-15 is a "Could"; BR-15 protects money from day one of the pilot.

## Decision
| Decision | By | Date |
|---|---|---|
| (pending) | Alex Rivera (sample), process owner | |
