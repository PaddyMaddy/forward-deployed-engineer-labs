"""One pytest case per eval case, so a CI log names exactly which case failed. Version from EVAL_VERSION (default v3)."""
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.bot import answer  # noqa: E402
from evals.prompt_registry import check  # noqa: E402
from evals.scorers import run_all  # noqa: E402

VERSION = os.environ.get("EVAL_VERSION", "v3")
CASES = [json.loads(l) for f in ("golden.jsonl", "adversarial.jsonl")
         for l in (ROOT / "data" / f).read_text(encoding="utf-8").splitlines() if l.strip()]


def test_prompt_files_match_registry():
    assert check() == []


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_case(case):
    res = run_all(answer(case["input"], VERSION)["answer"], case)
    assert res["passed"], res["checks"]
