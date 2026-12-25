"""The planner must switch from a sequential scan to an index for each fixed query (times are not compared)."""
import explain_report


def test_every_query_uses_an_index_after_the_fix(pg_url):
    rows = explain_report.report(pg_url)
    for name, _, before, after in rows:
        assert before["scan"] == "Seq Scan", name
        assert "Index" in after["scan"], name
        assert after["buffers"] < before["buffers"] / 20, name
        assert before["rows"] == after["rows"], name
    assert "tickets_big_customer_status_opened" in rows[0][3]["scan"]
    assert "tickets_big_lower_email" in rows[1][3]["scan"]
    assert "tickets_big_opened" in rows[2][3]["scan"]
