import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")

import pandas_version


def test_pandas_gives_the_same_answer(tmp_path):
    df = pandas_version.read_csv(pandas_version.HERE / "data" / "tickets_full.csv")
    assert len(df) == 200 and str(df["opened_at"].dtype) == "datetime64[us, UTC]"
    df.to_parquet(tmp_path / "t", partition_cols=["opened_date"], engine="pyarrow")
    week = pd.read_parquet(tmp_path / "t", columns=["priority"],
                           filters=[("opened_date", "in", ["2026-11-15", "2026-11-16", "2026-11-17"])])
    assert week.groupby("priority").size().to_dict() == {"P1": 8, "P2": 7, "P3": 7}
