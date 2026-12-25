# Changes to these exercise files

- `COMMANDS.md`: corrected; the corrected file is in this folder. Build_all.sh, compose.yaml, shift_traffic.py, load.py, drift.sql and tests/ exist only in final/, not in the exercise root.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `get_petclinic.py`: `for p in sorted(x for x in root.rglob("*") if x.is_file() and ".git" not in x.relative_to(root).parts):` is now `files = (...same...); for p in sorted(files, key=lambda x: x.relative_to(root).as_posix()):`.
- `COMMANDS.md`: `(no wait before the first sync)` is now `Wait until the monolith answers (curl http://127.0.0.1:9981/vets); before that the sync returns 500.`.
- `COMMANDS.md`: now has `python load.py 200, python shift_traffic.py 100 (refused: one step at a time), python shift_traffic.py 50, ...`.
- `COMMANDS.md`: now has `python shift_traffic.py 100, python load.py 100, docker compose restart monolith (wait for the monolith), ...`.
- `COMMANDS.md`: `(no command for n118 'Open traffic-history dot jsonl')` is now `cat traffic-history.jsonl (after the golden master)`.
- `COMMANDS.md`: now has `... docker compose start vets-db, python shift_traffic.py 10 (refused: only 0 comparisons since the rollback); watch in the second terminal, the rest in the first`.
- `final/shift_traffic.py`: `_lines(): json.loads on every line of the log` is now `_lines(): skips unreadable lines (corrected copy in exercise_fixed/final/shift_traffic.py)`.
