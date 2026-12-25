"""Data loading shared by the mini-lab modules."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def read(name: str) -> list[dict]:
    with (DATA / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))
