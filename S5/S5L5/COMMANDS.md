# Branches, Merge vs Rebase, Pull Requests, Reviews and Releases: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Local practice

```bash
bash git_lab.sh
cd practice-repos/merge-demo && git log --oneline --graph --all
```

## 2. GitHub (needs gh auth login)

```bash
gh repo create paddymaddy/ticket-tools --private --source . --push
git switch -c feature/search
git push -u origin feature/search
gh pr create --web
gh pr review 1 --approve
gh pr merge 1 --squash --delete-branch
```

## 3. Release

```bash
git switch main && git pull
git tag -a v1.1.0 -m "v1.1.0: search + VPN triage"
git push --tags
gh release create v1.1.0 --generate-notes
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `bash git_lab.sh`: bash git_lab.sh (Git Bash first on PATH). On Windows `bash` can resolve to WSL, which fails without a Linux distro.
