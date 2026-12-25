import json
from pathlib import Path

import polars as pl
import pytest

import checks
import run_pipeline

ROOT = Path(__file__).resolve().parent.parent


def test_each_check_finds_its_row():
    df = pl.DataFrame({"id": ["A", "B", "B", None], "n": [1.0, 50.0, 2.0, 3.0], "who": ["Paddy", "", "Maddy", "X"]})
    r = {(c["expect"], c.get("column")): checks.run_check(df, c) for c in [
        {"expect": "column_values_not_null", "column": "id"}, {"expect": "column_values_unique", "column": "id"},
        {"expect": "column_values_between", "column": "n", "min": 0, "max": 12},
        {"expect": "column_values_in_set", "column": "who", "values": ["Paddy", "Maddy"]},
        {"expect": "column_values_not_null", "column": "who"}]}
    assert r[("column_values_not_null", "id")].failed_rows == [3]
    assert r[("column_values_unique", "id")].failed_rows == [2]
    assert r[("column_values_between", "n")].failed_rows == [1]
    assert r[("column_values_in_set", "who")].failed_rows == [3]       # blank is a not_null problem, not an in_set one
    assert r[("column_values_not_null", "who")].failed_rows == [1]


def test_blocking_check_stops_the_run(tmp_path, pg_url):
    tiny = tmp_path / "tiny.csv"
    tiny.write_text("entry_id,ticket_id,agent,hours,entry_date\nTE-1001,5001,Paddy,1.0,2026-11-02\n")
    with pytest.raises(SystemExit, match="row_count_between"):
        run_pipeline.run(pg_url, tiny, tmp_path / "out")


def test_pipeline_quarantines_and_reconciles(tmp_path, pg_url):
    r = run_pipeline.run(pg_url, out=tmp_path / "out")
    assert r["quarantine"]["entry_id"].to_list() == ["TE-1003", "TE-1032", "TE-1033", "TE-1034"]
    assert r["staged"] == 30
    totals = {side: (n, str(h)) for side, n, h in r["recon"]["totals"]}
    assert totals == {"system_of_record": (30, "52.50"), "extract": (30, "54.50")}     # same count, different data
    assert [(e, i) for e, i, *_ in r["recon"]["rows"]] == [
        ("TE-1007", "missing_in_extract"), ("TE-1012", "different"), ("TE-1031", "not_in_system_of_record")]
    files = list((tmp_path / "out" / "lineage").glob("*.json"))
    event = json.loads(files[0].read_text())
    assert event["eventType"] == "COMPLETE" and len(event["inputs"][0]["facets"]["dataQualityAssertions"]["assertions"]) == 7
    assert (tmp_path / "out" / "quarantine.csv").read_text().count("\n") == 5
