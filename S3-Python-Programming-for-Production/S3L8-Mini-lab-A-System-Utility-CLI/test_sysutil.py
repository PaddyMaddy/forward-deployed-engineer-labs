import json

import sysutil


def make_tree(tmp_path):
    (tmp_path / "a").mkdir(); (tmp_path / "b").mkdir(); (tmp_path / ".git").mkdir()
    (tmp_path / "a" / "report.csv").write_text("x" * 5000)
    (tmp_path / "b" / "report-copy.csv").write_text("x" * 5000)
    (tmp_path / "b" / "notes.txt").write_text("hello")
    (tmp_path / ".git" / "pack").write_text("y" * 99999)
    return tmp_path


def test_largest_skips_git(tmp_path):
    root = make_tree(tmp_path)
    files = [x["file"] for x in sysutil.cmd_largest(root, sysutil.Config(), 2)]
    assert len(files) == 2 and all(".git" not in f for f in files)


def test_dupes_by_content(tmp_path):
    root = make_tree(tmp_path)
    assert sysutil.cmd_dupes(root, sysutil.Config()) == [["a/report.csv", "b/report-copy.csv"]]


def test_env_exit_code(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "sysutil.toml").write_text('required_env = ["PM_TEST_VAR"]\n')
    monkeypatch.delenv("PM_TEST_VAR", raising=False)
    assert sysutil.main(["--json", "env"]) == 1
    assert json.loads(capsys.readouterr().out) == {"PM_TEST_VAR": "MISSING"}
    monkeypatch.setenv("PM_TEST_VAR", "1")
    assert sysutil.main(["env"]) == 0


def test_disk_reports_percent(tmp_path):
    d = sysutil.cmd_disk(tmp_path, sysutil.Config())
    assert 0 <= d["used_pct"] <= 100 and d["free"] > 0
