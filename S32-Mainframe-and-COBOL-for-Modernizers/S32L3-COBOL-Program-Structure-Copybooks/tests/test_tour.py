from pathlib import Path

from program_tour import tour

S = Path(__file__).resolve().parents[1] / "samples"


def test_batch_program():
    t = tour(S / "PMSTMT1B.cbl")
    assert t["kind"] == "batch" and [d for d, _ in t["divisions"]] == ["IDENTIFICATION", "ENVIRONMENT", "DATA", "PROCEDURE"]
    assert t["copybooks"] == ["PMACCT"] and t["files"] == ["ACCT-IN -> DD ACCTIN"]
    assert t["paragraphs"] == ["0000-MAIN", "1000-READ", "2000-PROCESS", "9000-REPORT"]


def test_cics_program():
    t = tour(S / "PMACCV0C.cbl")
    assert t["kind"] == "online (CICS)"
    assert t["cics"] == {"SEND MAP": 2, "RECEIVE MAP": 1, "READ DATASET": 1, "XCTL PROGRAM": 1, "RETURN TRANSID": 1}
