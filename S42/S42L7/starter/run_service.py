"""Start the answer service with the settings in service.env.   python run_service.py --port 9951"""
import argparse
import os
from pathlib import Path

import uvicorn

from envfile import read_env

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=9951)
    env = read_env(Path(__file__).parent / "service.env")
    os.environ.update({**env, "KB_PATH": str(Path(__file__).parent / env["KB_PATH"])})
    uvicorn.run("app:app", host="127.0.0.1", port=ap.parse_args().port, log_level="warning")
