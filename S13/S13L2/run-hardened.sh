#!/usr/bin/env bash
# Run the image with a hardened runtime profile.
set -euo pipefail
docker run --rm --name summary-api -p 8000:8000 \
  --read-only --tmpfs /tmp:rw,size=16m \
  --cap-drop ALL --security-opt no-new-privileges:true \
  --memory 512m --cpus 1 --pids-limit 128 \
  -e APP_VERSION=1.0.0 \
  paddymaddy/summary-api:1.0.0
