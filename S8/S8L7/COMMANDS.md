# Ingest, Validate and Reconcile a Messy Customer Extract: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. One PostgreSQL for every run (second terminal; keep it running)

```bash
python pgtemp.py   # prints an address such as postgresql://paddy@127.0.0.1:54330/postgres
```

## 2. Run

```bash
export DATABASE_URL=postgresql://paddy@127.0.0.1:54330/postgres   # the address printed above; PowerShell: $env:DATABASE_URL = "..."
python data/make_crm_export.py
python run.py
python run.py   # again: nothing changes
pytest -q
```

## 3. Publish to Kafka (broker from the Kafka demo)

```bash
KAFKA_BOOTSTRAP=localhost:9092 python run.py
docker exec kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic crm-account-changes --from-beginning --formatter-property print.key=true --max-messages 5
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `docker exec kafka /opt/kafka/bin/kafka-console-consumer.sh ...`: in Git Bash, run export MSYS_NO_PATHCONV=1 first.
