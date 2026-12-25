# Parallel Run, Progressive Traffic and Rollback: Commands

Every command shown in the video, in order. Run them in bash from the `final/` folder (your copy of `starter/` with the other files of `final/` added), with `petclinic/` upgraded as in the OpenRewrite lecture. On Windows use Git Bash.

## 0. Set-up (once, not shown in the video)

```bash
# Git Bash on Windows only: keep LF line endings in petclinic/ and in its format check
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.autocrlf GIT_CONFIG_VALUE_0=false
export MAVEN_OPTS=-Dspring-javaformat.lineSeparator=LF
python get_petclinic.py
bash upgrade.sh
python apply_agent_fix.py petclinic/build.gradle
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt    # Windows: . .venv/Scripts/activate
```

## 1. Build, start and sync

Wait until the monolith answers (`curl http://127.0.0.1:9981/vets`); before that the sync returns 500.

```bash
bash build_all.sh
docker compose up -d
curl -X POST http://127.0.0.1:9982/internal/sync-from-legacy
```

## 2. The guard needs evidence: parallel run

```bash
python shift_traffic.py status
python shift_traffic.py 10
python shift_traffic.py shadow
python load.py 100
curl http://127.0.0.1:9983/__parallel/stats
```

## 3. Drift caught by the parallel run

```bash
docker compose exec -T vets-db psql -U vets -d vets < drift.sql
python load.py 40
tail -1 reports/parallel-run.jsonl
python shift_traffic.py 10
curl -X POST http://127.0.0.1:9982/internal/sync-from-legacy
python load.py 40
python shift_traffic.py 10
```

## 4. Progressive traffic

At 10 percent, 200 requests give about 20 answers from vets-service. If the guard says it served fewer than 20, run `python load.py 200` again.

```bash
python load.py 200
python shift_traffic.py 100        # refused: one step at a time
python shift_traffic.py 50
python load.py 200
python shift_traffic.py 100
```

## 5. Rollback drill at 50 percent (watch in a second terminal)

```bash
python shift_traffic.py 50
python load.py 200
python shift_traffic.py watch      # second terminal, in final/
docker compose stop vets-db        # first terminal from here on
python load.py 100
python load.py 100
docker compose start vets-db
python shift_traffic.py 10         # refused: only 0 comparisons since the rollback
```

## 6. Back up again, prove, clean up

Wait a few seconds after `docker compose start vets-db`, and again after `docker compose restart monolith` until the monolith answers.

```bash
python shift_traffic.py shadow
python load.py 40
python shift_traffic.py 10
python load.py 250
python shift_traffic.py 50
python load.py 200
python shift_traffic.py 100
python load.py 100
docker compose restart monolith
python characterize.py check http://127.0.0.1:9980 golden/legacy-java8.json
cat traffic-history.jsonl
python -m pytest -q
docker compose down -v
```
