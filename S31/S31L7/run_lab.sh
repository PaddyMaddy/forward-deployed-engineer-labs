#!/usr/bin/env bash
# Whole CDC lab in order (Docker required). Each step prints what it does.
set -euo pipefail
cd "$(dirname "$0")"
echo "[1/6] start containers"; docker compose up -d
echo "[2/6] wait for Kafka Connect"; until curl -fs localhost:8083/connectors >/dev/null; do sleep 3; done
echo "[3/6] register the Debezium connector"; curl -fs -X POST -H "Content-Type: application/json" --data @connector/legacy-source.json localhost:8083/connectors >/dev/null
sleep 10; curl -s localhost:8083/connectors/legacy-custmast/status; echo
echo "[4/6] snapshot -> new schema"; python -m cdc.consumer --max-idle 10
echo "[5/6] live changes in the legacy table"
docker compose exec -T legacy-db psql -U postgres -d legacy -c "UPDATE legacy.custmast SET stat_cd='A', cr_lmt_cts=4500000 WHERE cust_no='0001000101'" \
  -c "INSERT INTO legacy.custmast VALUES ('0001000104','FRESH GOODS (SAMPLE)','A',1200000,'20261130')" -c "DELETE FROM legacy.custmast WHERE cust_no='0001000103'"
python -m cdc.consumer --max-idle 10
echo "[6/6] reconcile"; python -m validate.reconcile
