"""backlog_to_gh.py: print the GitHub CLI commands that create the same backlog in GitHub Issues + a GitHub Project.

Dry run by default (prints commands); review them, then run them yourself after `gh auth login`.
Note: the Iteration field (sprints) is created in the project's web settings; `gh project field-create` supports
TEXT, SINGLE_SELECT, DATE and NUMBER fields.
Usage:  python github/backlog_to_gh.py backlog/claimpilot_backlog.csv paddymaddy/claimpilot paddymaddy
"""
import csv
import shlex
import sys


def commands(path, repo, owner, project_no="1"):
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    q = shlex.quote
    out = [f"gh project create --owner {owner} --title {q('ClaimPilot delivery')}",
           f"gh project field-create {project_no} --owner {owner} --name {q('Story points')} --data-type NUMBER",
           f"gh project field-create {project_no} --owner {owner} --name Epic --data-type SINGLE_SELECT --single-select-options "
           + q(",".join(r["Summary"] for r in rows if r["Work type"] == "Epic")),
           f"gh label create claimpilot --repo {repo} --color 1D76DB --force"]
    epics = {r["Work item ID"]: r["Summary"] for r in rows if r["Work type"] == "Epic"}
    for r in rows:
        if r["Work type"] != "Story":
            continue
        body = r["Description"] + f"\n\nEpic: {epics.get(r['Parent'], '')}\nStory points: {r['Story point estimate']}"
        out.append(f"gh issue create --repo {repo} --title {q(r['Summary'])} --body {q(body)} --label claimpilot")
    out.append(f"# then add each issue to the project: gh project item-add {project_no} --owner {owner} --url <issue URL>")
    return out


if __name__ == "__main__":
    cmds = commands(*sys.argv[1:4])
    print("\n".join(cmds))
    print(f"# {sum(c.startswith('gh issue create') for c in cmds)} issues; review, then run these commands after `gh auth login`")
