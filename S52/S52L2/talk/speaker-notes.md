# Speaker notes: architecture talk (15 minutes + 5 Q&A)

| Slide | Say (key point) | Time |
|---|---|---|
| 1 | Who I am, what the client needed, one sentence result | 0:45 |
| 2 | Numbers first. Pause after "could not be changed". | 1:30 |
| 3 | Constraints build trust: what we refused to do and why | 1:30 |
| 4 | Walk the request path left to right; name each box's job | 3:00 |
| 5 | Shadow mode story: the bug we found before customers did | 2:00 |
| 6 | Show the clause citations; "an auditor can read this" | 1:30 |
| 7 | Evidence, not opinions: evals, UAT, gate | 1:30 |
| 8 | Results; say "pilot, 6 weeks" and where the numbers come from | 1:30 |
| 9 | Honest lessons | 1:00 |
| 10 | Q&A; have the demo ready as a backup answer | 5:00 |

## Likely questions and short answers
- *Why not replace the core system?* Out of scope and risk; the facade lets us move capability by capability.
- *What if the model is wrong?* It proposes; adjusters decide; SIU claims cannot be paid; overrides are tracked.
- *Cost?* Under one cent per claim (about $0.0087) in the eval run with illustrative prices; budgets per business unit.
