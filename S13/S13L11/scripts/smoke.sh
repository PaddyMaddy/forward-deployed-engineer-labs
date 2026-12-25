#!/usr/bin/env bash
# Fail the deployment if the new version does not answer correctly.
set -euo pipefail
URL="$1"
for i in 1 2 3 4 5; do
  if curl -fsS --max-time 5 "$URL/health" | grep -q '"status":"ok"'; then
    curl -fsS --max-time 10 -X POST "$URL/summarize" -H 'content-type: application/json' \
      -d '{"text":"Smoke test.\n\nThe pipeline deployed a new version. This request checks that it answers."}' | grep -q '"summary"'
    echo "smoke test passed: $URL"; exit 0
  fi
  sleep 6
done
echo "smoke test FAILED: $URL"; exit 1
