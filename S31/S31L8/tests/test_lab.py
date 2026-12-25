from pathlib import Path

import walkthrough


def test_whole_migration(tmp_path: Path):
    log = walkthrough.run(tmp_path)
    assert log[0].endswith("4 invoices, 2 customers")
    assert log[1].endswith("0 differences")
    assert "ADVANCE to 5%" in log[2] and "240 compared, 240 match" in log[2]
    assert "before relay 1 differences; relay sent 1; after: 0 differences" in log[3]
    assert "writes -> new service (new); reverse relay sent 1; monolith copy matches: True" in log[4]
    assert "writes -> legacy (legacy), forward relay sent 2" in log[5] and "300/300 matching" in log[5]
