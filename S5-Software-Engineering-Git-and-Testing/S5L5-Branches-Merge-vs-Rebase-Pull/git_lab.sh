#!/usr/bin/env bash
# Build a practice repository and show merge vs rebase side by side. Safe: works only inside ./practice-repos
set -euo pipefail
ROOT="$(pwd)/practice-repos"; rm -rf "$ROOT"; mkdir -p "$ROOT"
export GIT_AUTHOR_NAME=Paddy GIT_AUTHOR_EMAIL=paddy@paddymaddy.com GIT_COMMITTER_NAME=Paddy GIT_COMMITTER_EMAIL=paddy@paddymaddy.com

base() {   # $1 = folder: a repo with main + feature/search, both moved on
  git init -q -b main "$1"; cd "$1"
  printf 'def triage(t):\n    return "general"\n' > app.py; git add .; git commit -qm "feat: triage stub"
  git switch -qc feature/search
  printf 'def search(q):\n    return []\n' > search.py; git add .; git commit -qm "feat(search): add search()"
  printf 'def search(q):\n    return [q]\n' > search.py; git commit -qam "fix(search): return the query"
  git switch -q main
  printf 'def triage(t):\n    return "network" if "vpn" in t.lower() else "general"\n' > app.py; git commit -qam "feat: VPN rule"
}

echo "=== MERGE: keeps the branch history, adds a merge commit"
( base "$ROOT/merge-demo"; git merge -q --no-ff feature/search -m "Merge branch 'feature/search'"; git log --oneline --graph --all | sed 's/^/  /' )

echo "=== REBASE: replays the branch on top of main, history stays a straight line"
( base "$ROOT/rebase-demo"; git switch -q feature/search; git rebase -q main; git switch -q main; git merge -q --ff-only feature/search
  git log --oneline --graph | sed 's/^/  /' )

echo "=== RELEASE: annotated tag on the rebased main"
( cd "$ROOT/rebase-demo"; git tag -a v1.1.0 -m "v1.1.0: search + VPN triage"; git describe --tags; git tag -n1 )
