from restore_drill import drill


def test_restore_drill_meets_targets(tmp_path):
    r = drill(tmp_path / "drill")
    assert r["restored_ok"] and r["meets_targets"] and r["rows_lost"] == 7
