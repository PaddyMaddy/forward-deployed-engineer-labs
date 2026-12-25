"""IT operations tools that act on a sandbox folder (workspace/): a user directory, home folders and allowlisted scripts.
Every action returns how to undo it (a compensation), which the executor records in a journal."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

HERE = Path(__file__).parent
SANDBOX = HERE / "workspace"
SCRIPTS = HERE / "scripts"
PROTECTED = {"paddy.admin"}                       # accounts an agent may never touch
RISK = {"disable_user": "low", "revoke_vpn": "low", "archive_home": "medium", "run_script": "medium", "delete_user": "high"}


def reset_sandbox() -> None:
    shutil.rmtree(SANDBOX, ignore_errors=True)
    shutil.copytree(HERE / "seed", SANDBOX)


def _dir() -> dict:
    return json.loads((SANDBOX / "directory.json").read_text())


def _save(d: dict) -> None:
    (SANDBOX / "directory.json").write_text(json.dumps(d, indent=1))


# ---------- argument schemas (validated before anything runs) ----------
class UserArgs(BaseModel):
    user: str = Field(pattern=r"^[a-z][a-z0-9.]{2,30}$")


class ScriptArgs(BaseModel):
    script: Literal["export_audit.py"]             # an allowlist, not a free command line


SCHEMAS = {"disable_user": UserArgs, "revoke_vpn": UserArgs, "archive_home": UserArgs, "delete_user": UserArgs, "run_script": ScriptArgs}


# ---------- actions and their compensations ----------
def set_flag(user: str, flag: str, value: bool) -> dict:
    d = _dir()
    if user not in d["users"]:
        raise ValueError(f"unknown user {user}")
    before = d["users"][user][flag]
    d["users"][user][flag] = value
    _save(d)
    return {"done": f"{user}.{flag} = {value}", "undo": ("set_flag", {"user": user, "flag": flag, "value": before})}


def disable_user(user: str) -> dict:
    return set_flag(user, "enabled", False)


def revoke_vpn(user: str) -> dict:
    return set_flag(user, "vpn", False)


def archive_home(user: str) -> dict:
    src = SANDBOX / "home" / user
    if not src.is_dir():
        raise FileNotFoundError(f"home folder of {user} not found")
    dst = SANDBOX / "archive" / user
    dst.parent.mkdir(exist_ok=True)
    shutil.move(src, dst)
    return {"done": f"moved home/{user} to archive/{user}", "undo": ("move_back", {"user": user})}


def move_back(user: str) -> dict:
    shutil.move(SANDBOX / "archive" / user, SANDBOX / "home" / user)
    return {"done": f"restored home/{user}"}


def delete_user(user: str) -> dict:
    d = _dir()
    removed = d["users"].pop(user)
    _save(d)
    return {"done": f"deleted {user}", "undo": ("recreate_user", {"user": user, "record": removed})}


def recreate_user(user: str, record: dict) -> dict:
    d = _dir()
    d["users"][user] = record
    _save(d)
    return {"done": f"recreated {user}"}


def run_script(script: str) -> dict:
    """Sandboxed: allowlisted file, no shell, fixed interpreter, cwd = sandbox, empty environment, 10 s timeout."""
    path = (SCRIPTS / script).resolve()
    if path.parent != SCRIPTS.resolve():
        raise PermissionError("script outside the allowlisted folder")
    p = subprocess.run([sys.executable, "-I", str(path)], cwd=SANDBOX, env={}, capture_output=True, text=True, timeout=10, shell=False)
    if p.returncode:
        raise RuntimeError(p.stderr.strip()[-200:])
    return {"done": p.stdout.strip(), "undo": None}


ACTIONS = {"disable_user": disable_user, "revoke_vpn": revoke_vpn, "archive_home": archive_home, "delete_user": delete_user,
           "run_script": run_script, "set_flag": set_flag, "move_back": move_back, "recreate_user": recreate_user}


def tool_specs() -> list[dict]:
    """The schemas the model sees (OpenAI / Anthropic style JSON Schema from the same Pydantic models)."""
    return [{"name": n, "description": f"{n.replace('_', ' ')} (risk: {RISK[n]})", "parameters": m.model_json_schema()} for n, m in SCHEMAS.items()]
