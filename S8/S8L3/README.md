# Event Streams with Kafka: Ordering and Idempotency: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Keep events in order where it matters and make consumers safe against duplicates and replays.

## What's inside
| Folder / file | What it is |
|---|---|
| `pyproject.toml` | pytest settings |
| `docker-compose.yml` | Single-node Kafka 4.4 (KRaft) |
| `events.py` | Ticket events |
| `partitioner.py` | Kafka's murmur2 partitioner |
| `processor.py` | Idempotent, order-aware processing |
| `producer.py` | Producer (confluent-kafka) |
| `consumer.py` | Consumer with manual commits |
| `simulate.py` | Partitions, replays and stale events without a broker |
| `tests/` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "CSV, JSON, Parquet and Incremental Loads with CDC"
- Docker Desktop for the broker part

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment with uv: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux). Plain `python -m venv .venv` works too.
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. For the broker part: Docker Desktop, then `docker compose up -d` in this folder.

## Steps (same order as the video)
1. Run simulate.py and read the partition map and outcomes.
2. Start Kafka and create the topic with 3 partitions.
3. Run the producer, then the consumer; then reset partition 2 back 4 offsets and run the consumer again.
4. Describe the consumer group and read the lag.
5. Run the tests.

## Expected output
```
partition 0: - (0 events)
partition 1: ['INC0010007'] (4 events)
partition 2: ['INC0010002', 'INC0010004'] (8 events)
delivery order: 02v1 07v1 04v1 07v2 02v2 07v3 04v2 07v4 02v3 04v3 02v4 04v4
outcomes: {'applied': 12, 'duplicate': 4, 'stale': 1}
   ('INC0010002', 4, 'resolved', 'Maddy')
   ('INC0010004', 4, 'resolved', 'Maddy')
   ('INC0010007', 4, 'resolved', 'Maddy')

(real broker) python producer.py
INC0010002 v1 opened    -> partition 2 offset 0
INC0010004 v1 opened    -> partition 2 offset 1
...
INC0010004 v4 resolved  -> partition 2 offset 7
INC0010007 v1 opened    -> partition 1 offset 0
...
INC0010007 v4 resolved  -> partition 1 offset 3
not delivered: 0
(after --reset-offsets --shift-by -4 on partition 2) python consumer.py
p2@4 INC0010002 -> duplicate
p2@5 INC0010004 -> duplicate
p2@6 INC0010002 -> duplicate
p2@7 INC0010004 -> duplicate
[('INC0010002', 4, 'resolved', 'Maddy'), ('INC0010004', 4, 'resolved', 'Maddy'), ('INC0010007', 4, 'resolved', 'Maddy')]
```

## Troubleshooting
- Broker not available / connection refused -> Wait until the container is healthy (`docker compose logs kafka`), then retry
- Partition numbers differ from a Java producer -> Set partitioner=murmur2_random in confluent-kafka (librdkafka's default is consistent_random)
- Partition 0 gets nothing -> With few keys some partitions stay empty; partitions only spread load across many keys

## Try it yourself
- Add a `reopened` event type that moves a resolved ticket back to open, with the next version number. Produce it for one ticket, then replay that partition from the beginning. Confirm that the ticket ends as open and that every replayed event is reported as a duplicate, and add a test for it.
- Make the processor write state and the committed offset in the same SQLite transaction and resume from it.
- Add a fourth ticket and predict its partition with partition_for() before producing it.

## What this lab covers
Keep events in order where it matters and make consumers safe against duplicates and replays.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Broker
2. Produce and consume
3. Replay (as after a crash before commit; stop the consumer first)
4. Without a broker
5. Clean up
6. Corrections (use these instead)

See `CHANGES.md` for what was corrected compared with the first version of these files.
