"""shift_traffic.py without Docker: route files, the guard, one-step-at-a-time, rollback and the watch."""
import json

import pytest

import shift_traffic as st


FAST = {"compared": 100, "primary_p95_ms": 20.0, "candidate_p95_ms": 29.0}
SLOW = {"compared": 100, "primary_p95_ms": 20.0, "candidate_p95_ms": 31.0}


@pytest.fixture
def lab(tmp_path, monkeypatch):
    for name, rel in (("ROUTE", "routes/vets.conf"), ("ACCESS", "access.jsonl"), ("REPORT", "parallel-run.jsonl"), ("HISTORY", "history.jsonl")):
        monkeypatch.setattr(st, name, tmp_path / rel)
    (tmp_path / "routes").mkdir()
    monkeypatch.setattr(st, "read_stats", lambda: FAST)
    return tmp_path


def write(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


def comparisons(n, same=True, t="2026-12-01T10:00:00"):
    return [{"time": t, "path": "/vets", "same": same, "why": "same" if same else "$.x: 1 vs 2"} for _ in range(n)]


def test_render_modes():
    assert "default       monolith;" in st.render("monolith")
    assert "default       comparator;" in st.render("shadow")
    split = st.render("split 10")
    assert "10%  vets_service;" in split and "default       $vets_split;" in split
    assert st.share("split 50") == 50 and st.share("vets-service") == 100 and st.share("shadow") == 0


def test_guard_needs_a_clean_parallel_run(lab):
    assert st.main(["10", "--no-reload"]) == 2
    write(st.REPORT, comparisons(29) + comparisons(1, same=False))
    assert "1 of the last 30 differ" in st.guard(10)[0]
    write(st.REPORT, comparisons(30))
    assert st.main(["10", "--no-reload"]) == 0 and st.current() == "split 10"


def test_a_slow_candidate_is_refused(lab, monkeypatch, capsys):
    write(st.REPORT, comparisons(30))
    monkeypatch.setattr(st, "read_stats", lambda: SLOW)
    assert st.main(["10", "--no-reload"]) == 2 and "p95 latency 31 ms against 20 ms" in capsys.readouterr().out
    monkeypatch.setattr(st, "read_stats", lambda: FAST)
    assert st.main(["10", "--no-reload"]) == 0


def test_no_latency_figures_means_refused():
    assert "no latency figures" in st.latency_problem({}) and st.latency_problem(FAST) is None


def test_one_step_at_a_time_and_errors_block_the_next_step(lab, capsys):
    write(st.REPORT, comparisons(30))
    st.main(["10", "--no-reload"])
    assert st.main(["100", "--no-reload"]) == 2 and "next step is 50%" in capsys.readouterr().out
    since = st.last_change()
    write(st.ACCESS, [{"time": since, "uri": "/vets", "status": 500 if i < 3 else 200, "route": "vets_service"} for i in range(25)])
    assert "5xx rate 3/25" in st.guard(50)[0]
    write(st.ACCESS, [{"time": since, "uri": "/vets", "status": 200, "route": "vets_service"} for _ in range(25)])
    assert st.main(["50", "--no-reload"]) == 0


def test_rollback_is_never_guarded_and_old_evidence_does_not_count(lab):
    write(st.REPORT, comparisons(30, t="2000-01-01T00:00:00"))
    st.main(["10", "--no-reload"])
    st.main(["rollback", "--no-reload"])
    assert st.current() == "monolith"
    assert "only 0 comparisons" in st.guard(10)[0]          # comparisons from before the rollback are ignored


def test_watch_rolls_back_on_errors(lab):
    write(st.REPORT, comparisons(30))
    st.main(["10", "--no-reload"])
    st.ACCESS.write_text("")
    write(st.ACCESS, [{"time": "t", "uri": "/vets", "status": 500, "route": "vets_service"} for _ in range(12)])
    # watch() starts reading after the lines that exist when it starts: simulate errors arriving after start
    original = st._lines
    calls = {"n": 0}

    def lines(path):
        rows = original(path)
        if path == st.ACCESS and calls["n"] == 0:
            calls["n"] += 1
            return []
        return rows
    st._lines = lines
    try:
        assert st.watch(interval=0, reload=False, max_rounds=1) == 3
    finally:
        st._lines = original
    assert st.current() == "monolith" and "auto rollback" in st.HISTORY.read_text()
