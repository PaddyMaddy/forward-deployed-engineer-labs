# Parallel Run, Progressive Traffic and Rollback: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Spring Boot, Docker Compose, nginx as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Cut traffic over from a monolith to an extracted service with evidence at every step: a parallel run, a guard, small steps without restarts, and a rollback that works when you need it.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project as the lecture "An Anti-Corruption Layer and Extracting One Service with Its Own Data" left it |
| `final/parallel_run.py` | Parallel-run comparator |
| `final/shift_traffic.py` | Traffic steps, guard, rollback, watch |
| `final/load.py` | Traffic generator that counts who answered |
| `final/drift.sql` | The change the parallel run catches |
| `final/gateway/routes/vets.conf` | The route file: starts with the monolith for everyone |
| `COMMANDS.md` | Every command shown in the video, in order |
| `model-answer/` | One way to solve the task at the end of the video |

## Prerequisites
- The lecture "An Anti-Corruption Layer and Extracting One Service with Its Own Data" (its final/ is this lecture's starter/)
- Docker with Compose, Python 3.13+, curl

## Setup
1. Work in a copy of `final/` with `petclinic/` upgraded as in the lecture "Assessing and Upgrading the Java 8 App with OpenRewrite and AI". Its gateway/routes/vets.conf is the end state (100 percent to vets-service): copy `starter/gateway/routes/vets.conf` over it first so GET /vets starts on the monolith.
2. Docker with Compose v2; ports 9980-9983 on 127.0.0.1 only.
3. On Windows use Git Bash or WSL for the scripts.

## Steps (same order as the video)
1. Build, start and sync.
2. Try a step without evidence; run the parallel run.
3. Apply drift.sql, see the guard refuse, sync again.
4. Step to 10, 50 and 100 percent with traffic in between.
5. Drill: back to 50, start the watch, stop vets-db, watch the automatic rollback.
6. Recover and step up again; check the golden master; clean up.

## Expected output
```
mode: monolith (0% to vets-service); parallel-run comparisons: 0, different: 0; guard for next step: ['parallel run: only 0 comparisons (need 30); run shadow mode with traffic first']
REFUSED: parallel run: only 0 comparisons (need 30); run shadow mode with traffic first
route for GET /vets: shadow (0% to vets-service) - parallel run
  100  200  served by comparator
{"requests": 100, "compared": 100, "same": 100, "different": 0, "candidate_errors": 0, "mismatch_rate": 0.0, "primary_p95_ms": 142.1, "candidate_p95_ms": 71.6}
UPDATE 3                                   (drift.sql)
REFUSED: parallel run: 30 of the last 30 differ, e.g. $.vetList[1].specialties[0].name: "radiology" vs "Radiology"
{"clinicians":6,"specialties":3,"source":"monolith GET /vets"}      (sync again: the monolith is the system of record)
route for GET /vets: split 10 (10% to vets-service) - guard passed
  177  200  served by monolith
   23  200  served by vets_service
route for GET /vets: split 50 (50% to vets-service) - guard passed
route for GET /vets: vets-service (100% to vets-service) - guard passed
route for GET /vets: split 50 (50% to vets-service) - step down
watching vets-service (window 20 requests, rollback above 5% 5xx); mode split 50
   80  200  served by monolith
   20  500  served by vets_service             (vets-db stopped)
ALERT: vets-service 5xx 10/10 -> automatic rollback
route for GET /vets: monolith (0% to vets-service) - auto rollback: vets-service 5xx 10/10
  100  200  served by monolith
REFUSED: parallel run: only 0 comparisons (need 30); run shadow mode with traffic first
... shadow, 10, 50, 100 again ...
  100  200  served by vets_service
16/16 cases unchanged
```

## Troubleshooting
- `nginx refused the new route` -> Run `docker compose exec gateway nginx -t` to see the error; the previous route file was restored
- Your counts differ from the video -> split_clients is a hash of the request id: shares are close to 10 and 50 percent, not exact
- The guard keeps refusing after a rollback -> By design: run shadow mode with traffic again; evidence from before a rollback does not count
- Requests hang when vets-db is down -> Check the 2 s Hikari timeout in vets-service and the nginx proxy timeouts on /vets

## Try it yourself
- Make failed GETs on /vets fall back to the monolith (nginx error_page to a named location) and repeat the drill: how many users see an error now?
- Make the split sticky per client (hash a cookie instead of the request id).

## What this lab covers
Cut traffic over from a monolith to an extracted service with evidence at every step: a parallel run, a guard, small steps without restarts, and a rollback that works when you need it.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set-up (once, not shown in the video)
2. Build, start and sync
3. The guard needs evidence: parallel run
4. Drift caught by the parallel run
5. Progressive traffic
6. Rollback drill at 50 percent (watch in a second terminal)
7. Back up again, prove, clean up

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
