# Sprint 2 review and PoC readout: demo script (Feb 5, 2027, 14:00-15:00)

Audience (sample): Jordan Lee (COO), Alex Rivera, Chris Walker, Dana Kim, Dr. Robin Hart, Casey Nguyen.
Presenters: Paddy (drives), Maddy (facilitates, captures feedback live in `feedback_log.csv`).

## Before the meeting (checklist)
- [ ] Test environment green at 13:00; fallback recording of the same run ready (say it is a recording if used)
- [ ] Five past claims (masked) chosen with Chris: 2 clean, 1 smudged amount, 1 group policy, 1 duplicate
- [ ] Scorecard from the eval harness on the 1,000-claim golden set printed on one slide
- [ ] Feedback log open; decision log open

## Run of show
| Min | What we show | Who clicks | Question we ask the room |
|---|---|---|---|
| 0-5 | Sprint goal, what is done / not done (honestly) | Maddy | - |
| 5-15 | Clean claim: email in -> fields with confidence -> rules -> "would register" (PoC is offline) | Paddy | "Is anything on this screen wrong or missing for you?" (Dana) |
| 15-22 | Smudged amount: escalation, then the field beside the page | Paddy | "Would you trust this in 30 seconds?" (Dana, Chris) |
| 22-30 | Group policy and duplicate: rule results with ids | Paddy | "Are these the rules you use?" (Chris) |
| 30-40 | Scorecard: 96.4% critical-field accuracy (gate 95%), straight-through candidates 58%, worst five claims | Paddy | "Do these misses worry you?" (Dr. Hart) |
| 40-50 | Open feedback round, then PoC exit decision | Maddy | "Do we move to pilot build?" (Alex, Jordan) |
| 50-60 | Next sprint goal and asks (ServiceNow test instance, CR decisions) | Maddy | - |

## Rules
Show real behavior, including a miss; never edit data live to make a demo pass; every number has its sample size.
