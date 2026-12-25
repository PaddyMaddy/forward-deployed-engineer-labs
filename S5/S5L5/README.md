# Branches, Merge vs Rebase, Pull Requests, Reviews and Releases: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Git, GitHub as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Practise the Git workflow of a delivery team: branches, merge vs rebase, pull requests, reviews and releases.

## What's inside
| Folder / file | What it is |
|---|---|
| `git_lab.sh` | Creates practice repositories in `practice-repos/` (safe to delete) |
| `.github/` | Pull request template and CODEOWNERS to copy into your repo |
| `test_git_lab.py` | Checks the script's result |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- Git from the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama"; a GitHub account for the GitHub part

## Setup
1. Install Git (see the lecture "Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama"). For the GitHub part: install the GitHub CLI and run `gh auth login`.

## Steps (same order as the video)
1. Run `bash git_lab.sh` and compare the two graphs.
2. Create a GitHub repository and protect main with a ruleset.
3. Open a pull request from a feature branch; review and merge it.
4. Tag and publish a release.

## Expected output
```
=== MERGE: keeps the branch history, adds a merge commit
  *   99d69cc Merge branch 'feature/search'
  |\  
  | * e85681f fix(search): return the query
  | * 7187cad feat(search): add search()
  * | 39110be feat: VPN rule
  |/  
  * 9d5cf97 feat: triage stub
=== REBASE: replays the branch on top of main, history stays a straight line
  * 93f1f4d fix(search): return the query
  * 25a833c feat(search): add search()
  * 39110be feat: VPN rule
  * 9d5cf97 feat: triage stub
=== RELEASE: annotated tag on the rebased main
v1.1.0
v1.1.0          v1.1.0: search + VPN triage

(commit hashes include the commit time, so yours will differ)
```

## Troubleshooting
- Rebase conflict -> Fix the file, `git add` it, `git rebase --continue` (or `git rebase --abort` to go back)
- Push rejected after a rebase -> Your branch history changed: `git push --force-with-lease` on YOUR branch only, never on main

## Try it yourself
- Create a conflict on purpose (both branches edit app.py) and resolve it during the rebase.
- Add a required status check that runs `pytest`.

## What this lab covers
Practise the Git workflow of a delivery team: branches, merge vs rebase, pull requests, reviews and releases.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Local practice
2. GitHub (needs gh auth login)
3. Release
4. Corrections (use these instead)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
