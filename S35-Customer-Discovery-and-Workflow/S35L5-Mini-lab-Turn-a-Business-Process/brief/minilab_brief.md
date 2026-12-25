# Mini-lab brief: turn prior authorization intake into an AI automation opportunity

**Client:** Cascade Mutual Health (sample). **Your role:** FDE in discovery. **Time:** about 2 hours.

## Situation (April 2027, after the ClaimPilot pilot)
Alex Rivera (sample) asks: "ClaimPilot fixed paper claims intake. Can the same team help prior authorization intake?
Providers complain we are slow." Providers send prior authorization (PA) requests by fax (into a fax-to-email mailbox)
and through the CMH provider portal; intake coordinators key them into the utilization management (UM) module of
CoreClaims, and clinical reviewers (nurses) and medical directors decide.
For CMH's Medicare Advantage plans, the CMS Interoperability and Prior Authorization Final Rule (CMS-0057-F) requires
decisions within **72 hours for expedited** and **7 calendar days for standard** requests from Jan 1, 2026. CMH's own
target (sample) is **24 hours** for expedited requests.

## Your material
- `brief/raw_notes/`: an interview with the PA intake lead, a shadowing log of a coordinator and a note from the
  medical director (all sample).
- `data/time_motion_priorauth.csv` (60 requests), `data/decision_time_priorauth.csv` (300 expedited requests), `data/params.json`.

## What to produce (start from `starter/`, compare with `final/`)
1. `analysis/stakeholders.csv`, `analysis/nouns.csv`, `analysis/verbs.csv` (with tacit rules), then run
   `python tools/discovery_check.py <your analysis folder>`.
2. `process/as_is_priorauth.json` -> `.bpmn` with `tools/make_bpmn.py`, checked with `tools/check_bpmn.py`.
3. The baseline: `python tools/baseline.py data/params.json data/time_motion_priorauth.csv "" data/decision_time_priorauth.csv`.
4. `opportunities.csv` (at least 6 ideas, including ones you would NOT do), scored with `tools/opportunity_score.py`.
5. `opportunity_canvas.md`: the problem statement, the recommended opportunity, the metric it moves and what you need next.
