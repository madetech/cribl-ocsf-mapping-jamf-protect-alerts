#!/usr/bin/env bash
# Wait until the local Cribl container returns HTTP 200 from /api/v1/health.
set -euo pipefail

URL="${CRIBL_URL:-http://localhost:9000}/api/v1/health"
for _ in $(seq 1 60); do
  if curl -sf -o /dev/null "$URL"; then
    echo "Cribl is healthy at $URL"
    exit 0
  fi
  sleep 2
done
echo "ERROR: $URL did not return HTTP 200 after 120 seconds" >&2
exit 1
