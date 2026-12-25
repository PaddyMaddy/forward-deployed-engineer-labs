"""Create the sample images and audio before the tests if they are not there yet (they are generated, not shipped)."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent


def pytest_sessionstart(session):
    if (HERE / "make_samples.py").exists() and not list((HERE / "data" / "images").glob("*.png")):
        subprocess.run([sys.executable, "make_samples.py"], cwd=HERE, check=True, capture_output=True)
    if (HERE / "make_audio.py").exists() and not (HERE / "data" / "audio" / "support_call.wav").exists():
        subprocess.run([sys.executable, "make_audio.py"], cwd=HERE, check=True, capture_output=True)
