"""Run several coding-agent tasks on one repository without them stepping on each other.

Each task gets its own git worktree and branch (agent/<id>). The agent's output for the task (agent-output/<id>.patch,
the diff the agent produced) is applied and committed; then the orchestrator checks the task stayed in its lane, runs the
tests in that worktree, and merges the green, in-lane branches one by one into an integration branch.

Usage:
    python orchestrate.py                       # the three planned tasks
    python orchestrate.py --with-rogue          # add a task that leaves its lane (it is blocked)
    python orchestrate.py --with-rogue --no-lanes   # skip the lane check: watch the merge conflict instead
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = {**os.environ, "GIT_AUTHOR_NAME": "Paddy", "GIT_AUTHOR_EMAIL": "paddy@paddymaddy.com",
       "GIT_COMMITTER_NAME": "Paddy", "GIT_COMMITTER_EMAIL": "paddy@paddymaddy.com"}


def git(cwd: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, env=ENV, capture_output=True, text=True, check=check)


def make_repo(work: Path) -> Path:
    if work.exists():
        def _unlock(func, path, exc_info):  # Windows: git object files are read-only
            os.chmod(path, 0o700)
            func(path)
        shutil.rmtree(work, onerror=_unlock)
    repo = work / "triage"
    shutil.copytree(HERE / "base", repo)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "chore: base project")
    return repo


def run_task(repo: Path, task: dict, lanes: bool) -> dict:
    wt = repo.parent / f"wt-{task['id']}"
    git(repo, "worktree", "add", "-q", "-b", f"agent/{task['id']}", str(wt))
    git(wt, "apply", "--index", str(HERE / "agent-output" / f"{task['id']}.patch"))
    git(wt, "commit", "-qm", f"feat({task['id']}): {task['goal']}")
    changed = git(wt, "diff", "--name-only", "main...HEAD").stdout.split()
    outside = [c for c in changed if c not in task["lane"]]
    tests = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=wt, capture_output=True, text=True, check=False)
    summary = (tests.stdout.strip().splitlines() or ["no output"])[-1]
    status = "ready"
    if lanes and outside:
        status = "blocked: outside lane " + ", ".join(outside)
    elif tests.returncode:
        status = "blocked: tests failed"
    return {"id": task["id"], "agent": task["agent"], "files": changed, "tests": summary, "status": status}


def integrate(repo: Path, results: list[dict]) -> None:
    git(repo, "switch", "-q", "-c", "integration")
    for r in results:
        if r["status"] != "ready":
            continue
        m = git(repo, "merge", "--no-ff", "-q", "-m", f"Merge agent/{r['id']}", f"agent/{r['id']}", check=False)
        if m.returncode:
            conflicted = git(repo, "diff", "--name-only", "--diff-filter=U").stdout.split()
            git(repo, "merge", "--abort")
            r["status"] = "conflict in " + ", ".join(conflicted) + " (left for a human)"
        else:
            r["status"] = "merged"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="work", help="folder for the practice repository and worktrees")
    ap.add_argument("--with-rogue", action="store_true")
    ap.add_argument("--no-lanes", action="store_true")
    a = ap.parse_args()
    tasks = [t for t in json.loads((HERE / "tasks.json").read_text()) if a.with_rogue or not t.get("optional")]
    repo = make_repo(Path(a.work).resolve())
    results = [run_task(repo, t, lanes=not a.no_lanes) for t in tasks]
    integrate(repo, results)
    final = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=repo, capture_output=True, text=True, check=False)
    print(f"{'task':9} | {'agent':36} | {'tests in worktree':18} | result")
    for r in results:
        print(f"{r['id']:9} | {r['agent']:36} | {r['tests'][:18]:18} | {r['status']}")
    print("integration branch:", (final.stdout.strip().splitlines() or ["?"])[-1])
    print(git(repo, "log", "--oneline", "--graph", "-n", "12").stdout.rstrip())
    return 0 if final.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
