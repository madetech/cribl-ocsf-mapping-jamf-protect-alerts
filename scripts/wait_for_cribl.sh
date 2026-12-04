#!/usr/bin/env bash
# Wait until the local Cribl container is healthy and its admin password is set
# (scripts/cribl_set_admin_password.sh writes the marker file).
set -euo pipefail

CONTAINER="cribl-jamf-ocsf-test"
for _ in $(seq 1 90); do
  if docker exec "$CONTAINER" test -f /tmp/admin-password-set 2>/dev/null; then
    echo "Cribl is ready at ${CRIBL_URL:-http://localhost:9000}"
    exit 0
  fi
  sleep 2
done
echo "ERROR: Cribl did not set the admin password after 180 seconds. Read: docker logs $CONTAINER" >&2
exit 1
