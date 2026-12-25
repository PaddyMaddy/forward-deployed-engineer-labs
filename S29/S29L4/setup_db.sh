#!/usr/bin/env bash
# Create the helpdesk database, roles, policies and sample rows on a local PostgreSQL (needs psql and a superuser).
# PGHOST/PGPORT/PGUSER as usual; default superuser "postgres".
set -euo pipefail
cd "$(dirname "$0")"
psql -v ON_ERROR_STOP=1 -U "${PGUSER:-postgres}" -d postgres -c "DROP DATABASE IF EXISTS helpdesk" \
     -c "DROP ROLE IF EXISTS pm_app" -c "DROP ROLE IF EXISTS pm_svc_reporting" -c "DROP ROLE IF EXISTS pm_owner" \
     -c "CREATE DATABASE helpdesk"
for f in db/01_schema.sql db/02_policies.sql db/03_seed.sql; do
  psql -q -v ON_ERROR_STOP=1 -U "${PGUSER:-postgres}" -d helpdesk -f "$f"
done
echo "helpdesk database ready"
