# Changes to these exercise files

- `COMMANDS.md`: corrected; the corrected file is in this folder. Build_all.sh, compose.yaml, gateway/, vets-service/, characterize.py, cases-vets.json and tests/ exist only in final/, not in the exercise root.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `COMMANDS.md`: corrected; the corrected file is in this folder. Petclinic/ is not shipped and build_all.sh refuses to run without the upgraded monolith; python -m pytest needs pytest from requirements.txt.
- `get_petclinic.py`: `for p in sorted(x for x in root.rglob("*") if x.is_file() and ".git" not in x.relative_to(root).parts):` is now `files = (...same...); for p in sorted(files, key=lambda x: x.relative_to(root).as_posix()):`.
- `COMMANDS.md`: `(n121 'Run the sync again, call this endpoint again' has no command)` is now `curl -X POST http://127.0.0.1:9982/internal/sync-from-legacy, then curl http://127.0.0.1:9982/api/v2/clinicians again`.
- `COMMANDS.md`: `(no wait before the first sync)` is now `Wait until the monolith answers (curl http://127.0.0.1:9981/vets); before that the sync returns 500.`. From the README's troubleshooting: docker compose up -d returns before the monolith has started.
- `build_all.sh, upgrade.sh`: `run as is` is now `export MAVEN_OPTS=-Dspring-javaformat.lineSeparator=LF first`. Spring-javaformat validate fails on Windows: LF sources, CRLF expected.
