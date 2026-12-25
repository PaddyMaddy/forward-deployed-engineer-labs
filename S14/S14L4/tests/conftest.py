"""Make app/ and the top folder importable for the tests (pytest runs from tests/)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "app"), str(ROOT)]
