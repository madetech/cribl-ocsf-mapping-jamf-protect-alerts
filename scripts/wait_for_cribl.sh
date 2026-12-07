#!/usr/bin/env bash
# Wait until the local Cribl container is healthy, its admin password is set and it is registered
# (scripts/cribl_after_start.sh writes the marker file).
set -euo pipefail

CONTAINER="cribl-jamf-ocsf-test"
for _ in $(seq 1 90); do
  if docker exec "$CONTAINER" test -f /dev/shm/cribl-ready 2>/dev/null; then
    echo "Cribl is ready at ${CRIBL_URL:-http://localhost:9000}"
    exit 0
  fi
  sleep 2
done
echo "ERROR: Cribl did not finish scripts/cribl_after_start.sh after 180 seconds. Read: docker logs $CONTAINER" >&2
exit 1
