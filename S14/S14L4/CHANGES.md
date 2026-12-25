# Changes to these exercise files

- `COMMANDS.md`: `cd tests && pytest -q && cd ..` is now `cd tests; pytest -q; cd ..`. Windows PowerShell 5.1 has no && operator.
- `COMMANDS.md`: `kubectl -n paddymaddy-ai describe pod -l app.kubernetes.io/name=triage-api` is now `$p = kubectl -n paddymaddy-ai get pods -o name | Select-Object -First 1; kubectl -n paddymaddy-ai describe $p`. With -l it prints every matching pod (old and new) and the Events of the pod you want scroll out of view; describing one named pod keeps the Liveness probe failed events on screen.
- `COMMANDS.md`: `python load.py --url "http://localhost:8080/work?ms=50" --concurrency 20 --seconds 300` is now `unchanged`. No change needed; the load report lists one pod name, as the lesson says.
