import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@pytest.fixture(scope="session", autouse=True)
def sample_invoices():
    """Generate the sample PDFs once per test run (they are not shipped as binaries)."""
    if not (ROOT / "data" / "invoices" / "INV-2026-0418.pdf").exists():
        subprocess.run([sys.executable, str(ROOT / "scripts" / "make_samples.py")], check=True, capture_output=True)
