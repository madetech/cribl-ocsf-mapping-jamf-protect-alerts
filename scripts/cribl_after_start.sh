#!/usr/bin/env bash
# Runs inside the Cribl container as CRIBL_AFTER_START_CMD_1 (see docker-compose.yml).
#
# A fresh container has admin/admin, forces a password change at the first UI login, and shows the
# "Product Registration" form. This script, through the local API only:
#   1. sets the admin password to $CRIBL_ADMIN_PASSWORD (this also removes the forced change);
#   2. registers the free licence with $CRIBL_REGISTRATION_EMAIL, so the UI does not show the form.
#      The UI form would also send name and email from the browser to licenseaccept.cribl.io.
#      The API call does not: it only stores the email in the container.
# It then writes $MARKER, which scripts/wait_for_cribl.sh waits for.
# The container has no volume, so `make cribl-reset` always starts again from a fresh container.
set -u
API="http://localhost:9000/api/v1"
# /dev/shm is a new, empty tmpfs on every container start, so the marker never survives a
# restart. A marker in /tmp would survive and make wait_for_cribl.sh report ready too early.
MARKER=/dev/shm/cribl-ready

for _ in $(seq 1 90); do
  curl -sf -o /dev/null "$API/health" && break
  sleep 2
done

login() { # login <password>: prints a token, or nothing
  curl -s -X POST "$API/auth/login" -H 'Content-Type: application/json' \
    -d "{\"username\":\"admin\",\"password\":\"$1\"}" | sed -n 's/.*"token":"\([^"]*\)".*/\1/p'
}

TOKEN=$(login admin)
if [ -n "$TOKEN" ]; then
  BODY=$(printf '{"id":"admin","username":"admin","first":"admin","last":"admin","email":"admin","roles":["admin"],"password":"%s"}' "$CRIBL_ADMIN_PASSWORD")
  if curl -sf -o /dev/null -X PATCH "$API/system/users/admin" \
    -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d "$BODY"; then
    echo "cribl_after_start: admin password set from CRIBL_ADMIN_PASSWORD"
  else
    echo "cribl_after_start: ERROR: Cribl rejected the password. It needs 3 of: lowercase, uppercase (not first), number (not last), other." >&2
    exit 0
  fi
else
  echo "cribl_after_start: admin/admin login failed; the password is probably set already"
fi

TOKEN=$(login "$CRIBL_ADMIN_PASSWORD")
if [ -z "$TOKEN" ]; then
  echo "cribl_after_start: ERROR: login with CRIBL_ADMIN_PASSWORD failed" >&2
  exit 0
fi
if curl -sf -o /dev/null -X POST "$API/system/licenses/__register__" \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$CRIBL_REGISTRATION_EMAIL\"}"; then
  echo "cribl_after_start: free licence registered locally with $CRIBL_REGISTRATION_EMAIL"
else
  echo "cribl_after_start: ERROR: local licence registration failed" >&2
  exit 0
fi

# Registration reloads part of the API. Wait until it answers again.
for _ in $(seq 1 30); do
  curl -s "$API/system/info" -H "Authorization: Bearer $TOKEN" | grep -q '"isRegistered":true' && break
  sleep 2
done
touch "$MARKER"
