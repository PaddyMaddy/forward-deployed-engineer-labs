import shlex
import sys
from pathlib import Path

import pytest

from transform.compare_impl import run_impl

ROOT = Path(__file__).resolve().parents[1]


def test_python_rebuild_passes_the_harness():
    r = run_impl("python-rebuild", f"{shlex.quote(sys.executable)} -m service.batch_dd", "2026-11-30")
    assert r["ok"], r["diffs"]


def test_a_broken_implementation_is_reported():
    r = run_impl("broken", f"{shlex.quote(sys.executable)} -c pass", "2026-11-30")
    assert not r["ok"]


@pytest.mark.skipif(not (ROOT / "vendor/carddemo/app").exists(), reason="run tools/get_carddemo.py to build the Transform input package")
def test_input_package_has_the_program_and_its_copybooks():
    from transform.build_input_package import build
    m = build()
    assert "cbl/CBACT04C.cbl" in m["files"] and len(m["files"]) == 7
