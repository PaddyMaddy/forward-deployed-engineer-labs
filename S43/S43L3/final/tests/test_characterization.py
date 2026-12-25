"""Characterization tests: the golden files are the legacy batch's real output (GnuCOBOL run, 2026-11-30).
They pin today's behaviour, right or wrong, before anything is rewritten."""
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from service.interest import run_files
from tools.compare_outputs import compare

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden"


def test_python_service_matches_the_legacy_batch(tmp_path):
    stats = run_files(ROOT / "legacy" / "data", tmp_path, "2026-11-30").stats
    assert compare(GOLDEN, tmp_path) == []
    sysout = (GOLDEN / "SYSOUT.txt").read_text()
    assert f"interest transactions : {stats['transactions']:07d}" in sysout
    assert f"total interest posted :         {stats['total_interest']}" in sysout


@pytest.mark.skipif(shutil.which("cobc") is None, reason="GnuCOBOL (cobc) not installed: golden files still checked above")
def test_legacy_batch_still_produces_the_golden_output(tmp_path):
    env = dict(os.environ)
    out = tmp_path / "legacy"
    build = tmp_path / "build"
    build.mkdir()
    subprocess.run(["cobc", "-x", "-fsign=EBCDIC", "-I", str(ROOT / "legacy" / "cpy"), "-o", str(build / "INTCALC"),
                    str(ROOT / "legacy" / "cbl" / "INTCALC.cbl")], check=True)
    out.mkdir()
    env.update(DD_TCATBAL=str(ROOT / "legacy/data/TCATBAL.dat"), DD_DISCGRP=str(ROOT / "legacy/data/DISCGRP.dat"),
               DD_ACCTIN=str(ROOT / "legacy/data/ACCTDATA.dat"), DD_ACCTOUT=str(out / "ACCTOUT.dat"), DD_TRANOUT=str(out / "TRANOUT.dat"))
    r = subprocess.run([str(build / "INTCALC"), "2026-11-30"], env=env, capture_output=True, text=True, check=True)
    assert "total interest posted :         281.58" in r.stdout
    assert compare(GOLDEN, out) == []
