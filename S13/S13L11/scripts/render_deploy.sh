#!/usr/bin/env bash
# Deploy an exact image to a Render image-backed service through its deploy hook (the hook URL is a secret).
set -euo pipefail
HOOK="$1"; IMAGE="$2"
ENCODED=$(python3 -c "import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=''))" "$IMAGE")
curl -fsS -X POST "${HOOK}&imgURL=${ENCODED}" -o /dev/null
echo "deploy requested: $IMAGE"
