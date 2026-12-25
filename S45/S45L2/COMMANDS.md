# An Anti-Corruption Layer and Extracting One Service with Its Own Data: Commands

Every command shown in the video, in order. Run them in bash from the `final/` folder (your copy of `starter/` with the other files of `final/` added), with `petclinic/` upgraded as in the OpenRewrite lecture. On Windows use Git Bash.

## 0. Set-up (once, not shown in the video)

```bash
# Git Bash on Windows only: keep LF line endings in petclinic/ (Git for Windows defaults to core.autocrlf=true)
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.autocrlf GIT_CONFIG_VALUE_0=false
python get_petclinic.py
# On Windows (Git Bash) the formatting check expects CRLF while the sources use LF; this makes Maven expect LF
export MAVEN_OPTS=-Dspring-javaformat.lineSeparator=LF
bash upgrade.sh
python apply_agent_fix.py petclinic/build.gradle
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt    # Windows: . .venv/Scripts/activate
```

## 1. Test the new service (the tests need no container)

```bash
cd vets-service && mvn -B verify && cd ..
```

## 2. Build and start the lab

```bash
# On Windows (Git Bash) the formatting check expects CRLF while the sources use LF; this makes Maven expect LF
export MAVEN_OPTS=-Dspring-javaformat.lineSeparator=LF
bash build_all.sh
docker compose up -d
docker compose ps
```

## 3. Copy the vets data into the new service (run it twice: it is re-runnable)

Wait until the monolith answers (`curl http://127.0.0.1:9981/vets`); before that the sync returns 500.

```bash
curl -X POST http://127.0.0.1:9982/internal/sync-from-legacy
curl -X POST http://127.0.0.1:9982/internal/sync-from-legacy
docker compose exec vets-db psql -U vets -d vets -c "select c.given_name, c.family_name, c.legacy_vet_id, string_agg(cs.specialty_code, ', ' order by cs.specialty_code) as specialties from clinician c left join clinician_specialty cs on cs.clinician_id = c.id group by 1, 2, 3 order by 3;"
```

## 4. Both contracts and the gateway

```bash
curl http://127.0.0.1:9982/api/v2/clinicians
curl -X POST http://127.0.0.1:9982/internal/sync-from-legacy
curl http://127.0.0.1:9982/api/v2/clinicians        # same ids as before the sync
curl -X POST http://127.0.0.1:9980/internal/sync-from-legacy
curl -i http://127.0.0.1:9980/vets
curl -i -H "X-Route-To: vets-service" http://127.0.0.1:9980/vets
```

## 5. Prove the gateway changed nothing

```bash
python characterize.py check http://127.0.0.1:9980 golden/legacy-java8.json --cases cases-vets.json
python characterize.py check http://127.0.0.1:9980 golden/legacy-java8.json
```

## 6. Tests and clean-up

```bash
python -m pytest -q
docker compose down -v
```
