# Mini-lab brief: scope and cost the prior authorization automation, with a pilot plan

**Client:** Cascade Mutual Health (sample). **Input:** your opportunity canvas mini-lab (or `final/` of it): O2 rules, O1 AI
extraction and O3 completeness queries were recommended. **Time:** about 2 hours.

## Produce (start in `starter/`, compare with `final/`)
1. `process/to_be_priorauth.json` -> `.bpmn`: provider, ClaimPilot, coordinator, clinical reviewer, UM module lanes. Clinicians keep every determination.
2. `model/estimate.csv`: the work on top of the ClaimPilot platform; run `python model/estimate.py model/estimate.csv model/day_rates.csv`.
3. `model/assumptions.csv`: volume, effort, errors, tokens, run and one-time costs; run `python model/cost_model.py model/assumptions.csv out`.
4. `raid/raid_log.csv`: at least 3 risks, 2 assumptions, 2 dependencies, each with an owner and a date.
5. `pilot_plan.md`: scope, success metrics with baseline and target, entry and exit criteria, stop rules, timeline.
   Check it with `python tools/check_plan.py pilot_plan.md`.

Hint: the money case is positive, but the CMS-0057-F decision timeframes are the real driver. Say so in the plan.
