import pytest

import simulate
from events import TicketEvent, sample_stream
from partitioner import murmur2, partition_for
from processor import Processor


@pytest.mark.parametrize("data,expected", [          # test vectors from Kafka's own UtilsTest
    (b"21", -973932308), (b"foobar", -790332482), (b"a-little-bit-long-string", -985981536),
    (b"a-little-bit-longer-string", -1486304829), (b"lkjh234lh9fiuh90y23oiuhsafujhadof229phr9h19h89h8", -58897971),
    (b"abc", 479470107),
])
def test_murmur2_matches_kafka(data, expected):
    assert murmur2(data) == expected


def test_same_key_same_partition():
    assert {partition_for("INC0010004", 3) for _ in range(5)} == {2}
    parts = simulate.partitioned(sample_stream())
    for msgs in parts.values():
        for t in {m.ticket for m in msgs}:
            versions = [m.version for m in msgs if m.ticket == t]
            assert versions == sorted(versions)          # per-key order survives partitioning


def test_duplicates_and_stale_events_are_skipped():
    p = Processor()
    e1 = TicketEvent("INC1", 1, "opened", {}, event_id="a")
    e2 = TicketEvent("INC1", 2, "assigned", {"agent": "Maddy"}, event_id="b")
    assert [p.handle(e) for e in (e1, e2, e2, e1)] == ["applied", "applied", "duplicate", "duplicate"]
    assert p.handle(TicketEvent("INC1", 1, "opened", {}, event_id="c")) == "stale"
    assert p.state() == [("INC1", 2, "in_progress", "Maddy")]


def test_replay_gives_the_same_final_state(capsys):
    simulate.main()
    out = capsys.readouterr().out
    assert "outcomes: {'applied': 12, 'duplicate': 4, 'stale': 1}" in out
    assert out.count("resolved', 'Maddy')") == 3


def test_producer_and_consumer_settings():
    pytest.importorskip("confluent_kafka")
    import consumer
    import producer
    assert producer.CONFIG["enable.idempotence"] is True and producer.CONFIG["acks"] == "all"
    assert producer.CONFIG["partitioner"] == "murmur2_random"
    assert consumer.CONFIG["enable.auto.commit"] is False
