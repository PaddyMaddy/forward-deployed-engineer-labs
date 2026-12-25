# Turn a Business Process into an AI Automation Opportunity: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Discovery check on your work

```bash
python tools/discovery_check.py starter/analysis
```

## 2. AS-IS map

```bash
python tools/make_bpmn.py starter/process/as_is_priorauth.json starter/process/as_is_priorauth.bpmn
python tools/check_bpmn.py starter/process/as_is_priorauth.bpmn
```

## 3. Baseline and scoring

```bash
python tools/baseline.py data/params.json data/time_motion_priorauth.csv "" data/decision_time_priorauth.csv
python tools/opportunity_score.py final/opportunities.csv
```

In Windows PowerShell 5.1 an empty `""` argument is dropped, and baseline.py then fails with KeyError: 'critical_errors'. There, type the empty pair of quotes inside single quotes (PowerShell 7.3 and later, bash and zsh pass `""` as it is):

```powershell
python tools/baseline.py data/params.json data/time_motion_priorauth.csv '""' data/decision_time_priorauth.csv
```

## 4. Tests

```bash
pytest -q
```
