#!/usr/bin/env bash
# Is the service up? Checks the process, the port and the health URL, and prints the last log lines on failure.
# Usage: ./service_check.sh <process-name> <port> <health-url> [log-file]
set -uo pipefail
NAME="${1:?process name}"; PORT="${2:?port}"; URL="${3:?health url}"; LOG="${4:-}"
fail=0
# leave out this check itself and whatever started it: their command lines contain NAME too
PIDS=$(pgrep -af -- "$NAME" | grep -v "service_check.sh" | awk '{print $1}' || true)
if [ -n "$PIDS" ]; then echo "[OK]   process '$NAME' running (pid $(echo "$PIDS" | head -1))"
else echo "[FAIL] process '$NAME' not running"; fail=1; fi
if ss -ltn "sport = :$PORT" | grep -q LISTEN; then echo "[OK]   something listens on port $PORT"
else echo "[FAIL] nothing listens on port $PORT"; fail=1; fi
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 "$URL" || true)
if [ "$code" = "200" ]; then echo "[OK]   $URL -> 200"
elif [ -z "$code" ] || [ "$code" = "000" ]; then echo "[FAIL] $URL -> no answer"; fail=1
else echo "[FAIL] $URL -> HTTP $code"; fail=1; fi
if [ "$fail" -ne 0 ] && [ -n "$LOG" ] && [ -r "$LOG" ]; then echo "--- last 5 log lines"; tail -n 5 "$LOG"; fi
exit $fail
