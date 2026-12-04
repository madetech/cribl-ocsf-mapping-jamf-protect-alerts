#!/usr/bin/env bash
# Runs inside the Cribl container as CRIBL_AFTER_START_CMD_1 (see docker-compose.yml).
# A fresh container has admin/admin and forces a password change at the first UI login.
# This script sets the admin password to $CRIBL_ADMIN_PASSWORD through the API, which also
# removes the forced change. It then writes $MARKER, which scripts/wait_for_cribl.sh waits for.
# The container has no volume, so `make cribl-reset` always starts from admin/admin again.
set -u
API="http://localhost:9000/api/v1"
MARKER=/tmp/admin-password-set

for _ in $(seq 1 90); do
  curl -sf -o /dev/null "$API/health" && break
  sleep 2
done

TOKEN=$(curl -s -X POST "$API/auth/login" -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"admin"}' | sed -n 's/.*"token":"\([^"]*\)".*/\1/p')
if [ -z "$TOKEN" ]; then
  echo "set_admin_password: admin/admin login failed; the password is probably set already"
  touch "$MARKER"
  exit 0
fi

BODY=$(printf '{"id":"admin","username":"admin","first":"admin","last":"admin","email":"admin","roles":["admin"],"password":"%s"}' "$CRIBL_ADMIN_PASSWORD")
if curl -sf -o /dev/null -X PATCH "$API/system/users/admin" \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d "$BODY"; then
  echo "set_admin_password: admin password set from CRIBL_ADMIN_PASSWORD"
  touch "$MARKER"
else
  echo "set_admin_password: ERROR: Cribl rejected the password. It needs 3 of: lowercase, uppercase (not first), number (not last), other." >&2
fi
