# Event Streams with Kafka: Ordering and Idempotency: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Broker

```bash
docker compose up -d
docker exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic ticket-events --partitions 3 --replication-factor 1
docker exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic ticket-events
```

## 2. Produce and consume

```bash
python producer.py
python consumer.py
docker exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group ticket-state-builder
```

## 3. Replay (as after a crash before commit; stop the consumer first)

```bash
docker exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --group ticket-state-builder --topic ticket-events:2 --reset-offsets --shift-by -4 --execute
python consumer.py
```

To replay the whole partition from the beginning (for the learner task):

```bash
docker exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --group ticket-state-builder --topic ticket-events:2 --reset-offsets --to-earliest --execute
python consumer.py
```

## 4. Without a broker

```bash
python simulate.py
pytest -q
```

## 5. Clean up

```bash
docker compose down
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `docker exec kafka /opt/kafka/bin/kafka-topics.sh ... (and kafka-consumer-groups.sh)`: in Git Bash run `export MSYS_NO_PATHCONV=1` first, then the same commands.
