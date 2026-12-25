# Client Delivery Simulation: One Full Sprint to Demo: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Plan

```bash
python tools/capacity.py kit/team_availability.csv kit/history.json kit/sprint3_candidates.csv final/sprint3_plan.csv
```

## 2. Replay the sprint

```bash
python tools/sprint_sim.py final/sprint3_plan.csv kit/sprint3_events.csv "CP Sprint 3" final/sprint3_report.md
```

## 3. Tests

```bash
pytest -q
```
