import shutil
from pathlib import Path

import doctor
import restore_index

FINAL = Path(__file__).parent.parent
STARTER = FINAL.parent / "starter"

# The settings as found at the start of the incident (starter/service.env before the lab). The lab edits
# starter/service.env (CACHE_TTL, MAX_CONCURRENCY, RETRIES, FALLBACK_MODEL), so the test keeps its own copy.
STARTER_AS_FOUND = """\
# Ask PaddyMaddy production settings (as found at the start of the incident)
RELEASE=v44
MODEL=large
LARGE_MS=900
SMALL_MS=250
# outside condition in this lab: the model provider fails 8% of calls (do not change)
MODEL_ERROR_RATE=0.08
CACHE=memory
CACHE_TTL=0
MAX_CONCURRENCY=2
RETRIES=0
FALLBACK_MODEL=
KB_PATH=index/kb-index.jsonl
"""


def test_starter_settings_are_flagged(tmp_path):
    (tmp_path / "service.env").write_text(STARTER_AS_FOUND, encoding="utf-8")
    env = doctor.read_env(tmp_path / "service.env")
    ok, msg = doctor.check_settings(env)
    assert not ok and "CACHE_TTL=0" in msg and "MAX_CONCURRENCY=2" in msg and "no retry" in msg


def test_restore_skips_the_damaged_backup(tmp_path, capsys):
    shutil.copytree(STARTER / "backups", tmp_path / "backups")
    (tmp_path / "index").mkdir()
    (tmp_path / "index" / "kb-index.jsonl").write_text("{broken", encoding="utf-8")
    used = restore_index.restore(tmp_path / "index" / "kb-index.jsonl", tmp_path / "backups")
    assert used.name == "kb-index-20261129T0600Z.jsonl"
    assert "skip kb-index-20261130T0600Z.jsonl: checksum mismatch" in capsys.readouterr().out


def test_recovered_system_is_healthy():
    assert all(doctor.run(40, FINAL / "service.env").values())
