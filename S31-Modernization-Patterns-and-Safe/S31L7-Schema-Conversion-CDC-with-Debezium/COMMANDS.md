# Schema Conversion, CDC with Debezium, Validation and Cutover: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files, in Windows PowerShell.

## 1. Start

```powershell
docker compose up -d
curl.exe localhost:8083/
```

## 2. Connector

```powershell
curl.exe -X POST -H "Content-Type: application/json" --data "@connector/legacy-source.json" localhost:8083/connectors
curl.exe localhost:8083/connectors/legacy-custmast/status
```

## 3. Sync and change

```powershell
python -m cdc.consumer --max-idle 8
docker compose exec -T legacy-db psql -U postgres -d legacy -c "UPDATE legacy.custmast SET stat_cd='A', cr_lmt_cts=4500000 WHERE cust_no='0001000101'"
docker compose exec -T legacy-db psql -U postgres -d legacy -c "INSERT INTO legacy.custmast VALUES ('0001000104','FRESH GOODS (SAMPLE)','A',1200000,'20261130')"
docker compose exec -T legacy-db psql -U postgres -d legacy -c "DELETE FROM legacy.custmast WHERE cust_no='0001000103'"
python -m cdc.consumer --max-idle 8
docker compose exec -T target-db psql -U postgres -d crm -c "SELECT * FROM crm.customer ORDER BY 1"
```

## 4. Validate, then break the target on purpose

```powershell
python -m validate.reconcile
docker compose exec -T target-db psql -U postgres -d crm -c "UPDATE crm.customer SET credit_limit = 4500.00 WHERE id = 1000101"
python -m validate.reconcile
$LASTEXITCODE
docker compose exec -T target-db psql -U postgres -d crm -c "UPDATE crm.customer SET credit_limit = 45000.00 WHERE id = 1000101"
```

## 5. Unit tests

```powershell
pytest -q
```

## 6. Clean up

```powershell
docker compose down -v
```

## 7. Everything at once (Git Bash)

```powershell
& "C:\Program Files\Git\bin\bash.exe" run_lab.sh
```
