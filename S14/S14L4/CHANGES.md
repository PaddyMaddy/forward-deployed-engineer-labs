# Changes to these exercise files

- `COMMANDS.md`: `cd tests && pytest -q && cd ..` is now `cd tests; pytest -q; cd ..`. Windows PowerShell 5.1 has no && operator.
- `COMMANDS.md`: `kubectl -n paddymaddy-ai describe pod -l app.kubernetes.io/name=triage-api` is now `$p = kubectl -n paddymaddy-ai get pods -o name | Select-Object -First 1; kubectl -n paddymaddy-ai describe $p`. With -l it prints every matching pod (old and new) and the Events of the pod you want scroll out of view; describing one named pod keeps the Liveness probe failed events on screen.
- `COMMANDS.md`: corrected; the corrected file is in this folder. Windows PowerShell 5.1 strips the inner double quotes from a single-quoted JSON argument passed to a native program, so kubectl rejects it; escape each inner quote with a backslash.
- `COMMANDS.md`: `kubectl -n paddymaddy-ai describe pod oom-demo (Last State: OOMKilled, exit code 137)` is now `same command, then scroll up in the terminal`. The Last State block sits above Conditions and Events, so the terminal shows only the Events; scroll up to see Terminated, OOMKilled, exit code 137.
