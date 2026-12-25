# An Anti-Corruption Layer and Extracting One Service with Its Own Data: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Pull one capability out of a monolith properly: its own model and database, an anti-corruption layer that keeps old clients working, and a gateway that lets you move traffic later without touching clients.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | The project as the lecture "Assessing and Upgrading the Java 8 App with OpenRewrite and AI" left it |
| `final/vets-service/` | The extracted service (Spring Boot 4.2, its own PostgreSQL, ACL in acl/) |
| `final/gateway/` | nginx strangler gateway; routes/vets.conf decides who serves GET /vets |
| `final/compose.yaml` | The local lab |
| `final/build_all.sh` | Builds both jars and the images |
| `final/cases-vets.json` | Golden-master subset for /vets through the gateway |
| `COMMANDS.md` | Every command shown in the video, in order |
| `model-answer/` | One way to solve the task at the end of the video |

## Prerequisites
- The lecture "Assessing and Upgrading the Java 8 App with OpenRewrite and AI" (its final/ is this lecture's starter/, with petclinic/ upgraded)
- The lecture "Strangler Routing with an Anti-Corruption Layer" (strangler routing and anti-corruption layer ideas)
- JDK 21+, Maven 3.9+, Docker with Compose, Python 3.13+, curl

## Setup
1. Work in a copy of `final/`. You need `petclinic/` upgraded as in the lecture "Assessing and Upgrading the Java 8 App with OpenRewrite and AI": `python get_petclinic.py`, `bash upgrade.sh`, `python apply_agent_fix.py petclinic/build.gradle`.
2. Install Docker with Compose v2. The lab uses ports 9980-9982 on 127.0.0.1 only.
3. On Windows use Git Bash or WSL for the .sh scripts, and `curl.exe` in PowerShell.

## Steps (same order as the video)
1. Read the vets-service model, migration and acl/ package.
2. Run its tests.
3. Build and start the lab.
4. Sync the data twice and look at it in PostgreSQL.
5. Call the new API, the old contract, and the gateway with and without the header.
6. Check the golden master through the gateway.
7. Stop the lab with `docker compose down -v`.

## Expected output
```
vets-service: Tests run: 5, Failures: 0, Errors: 0, Skipped: 0  BUILD SUCCESS
gateway running 127.0.0.1:9980->80/tcp
monolith running 127.0.0.1:9981->8080/tcp
vets-db running 5432/tcp
vets-service running 127.0.0.1:9982->8080/tcp
{"source":"monolith GET /vets","specialties":3,"clinicians":6}      (the same again on the second run)
 given_name | family_name | legacy_vet_id |    specialties
 James      | Carter      |             1 |
 Helen      | Leary       |             2 | radiology
 Linda      | Douglas     |             3 | dentistry, surgery
 Rafael     | Ortega      |             4 | surgery
 Henry      | Stevens     |             5 | radiology
 Sharon     | Jenkins     |             6 |
[{"id":"6f053997-a696-393e-a92b-cbbf685b4b29","name":"James Carter","specialties":[]},{"id":"1c81caee-5532-35c5-a060-936d48e87c0e","name":"Helen Leary","specialties":["radiology"]}, ...]
gateway POST /internal/sync-from-legacy -> 404
X-Served-By: monolith            (GET /vets)
X-Served-By: vets_service        (GET /vets with X-Route-To: vets-service)
SAME  vets-json              GET  /vets
1/1 cases unchanged
16/16 cases unchanged            (whole golden master through the gateway)
```

## Troubleshooting
- vets-service exits: connection refused to vets-db -> Start with `docker compose up -d` (it waits for the database health check); check `docker compose logs vets-db`
- Sync returns 500 -> The monolith is still starting: wait until `curl http://127.0.0.1:9981/vets` answers, then sync again
- `DIFF new-owner` in the full check -> The monolith was not fresh: `docker compose restart monolith`, then check again
- Port already in use -> Another program uses 9980-9982: stop it or change the left-hand port numbers in compose.yaml

## Try it yourself
- Add a clinician through a new POST /api/v2/clinicians and see why it is not in the legacy view (no legacy id).
- Point vets-db at PostgreSQL 19 and read Flyway's warning.

## What this lab covers
Pull one capability out of a monolith properly: its own model and database, an anti-corruption layer that keeps old clients working, and a gateway that lets you move traffic later without touching clients.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Set-up (once, not shown in the video)
2. Test the new service (the tests need no container)
3. Build and start the lab
4. Copy the vets data into the new service (run it twice: it is re-runnable)
5. Both contracts and the gateway
6. Prove the gateway changed nothing
7. Tests and clean-up

See `CHANGES.md` for what was corrected compared with the first version of these files.
