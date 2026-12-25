import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "service" / "app"), str(ROOT / "tools")]


@pytest.fixture(scope="session")
def model_dir(tmp_path_factory):
    import train
    out = tmp_path_factory.mktemp("model")
    train.train(ROOT / "service" / "data" / "tickets.csv", out)
    return out
