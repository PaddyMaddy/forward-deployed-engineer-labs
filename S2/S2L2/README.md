# Python, uv, VS Code, Git, Docker, WSL, Node.js and Ollama: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Python, uv, VS Code, Git, Docker Desktop, WSL, Node.js, Ollama as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Install every tool used in the course and prove with one script that each one is on your PATH and new enough.

## What's inside
| Folder / file | What it is |
|---|---|
| `check_toolchain.py` | Checks every tool and its minimum version |
| `test_check_toolchain.py` | Tests for the version parser and the failure path |
| `requirements.txt` | Packages (only pytest; the checker uses the standard library) |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- A Windows 11 (23H2 or later), macOS (one of the three most recent major releases) or Ubuntu 24.04 machine with admin rights, 16 GB RAM recommended, 30 GB free disk
- Internet access for the installers

## Setup
1. Install the tools with the commands in `COMMANDS.md` for your operating system.
2. Open this folder in VS Code.

## Steps (same order as the video)
1. Windows only: install WSL 2 with Ubuntu and restart.
2. Install Git, VS Code, Node.js LTS, Docker Desktop and Ollama.
3. Install uv and Python 3.13 with uv.
4. Turn on the WSL 2 engine in Docker Desktop and run `hello-world`.
5. Pull a small Ollama model and ask it one question.
6. Run `uv run python check_toolchain.py`.
7. Run the tests: `uv run pytest -q`.

## Expected output
```
Tool            Found                             Minimum   Status
----------------------------------------------------------------------
Python          3.13.18                           3.13      OK
uv              0.13.10                           0.9       OK
Git             2.52.0                            2.45      OK
Node.js         26.13.0                           22.0      OK
...
All required tools OK
```

## Troubleshooting
- 'docker' is not recognized -> Start Docker Desktop once and open a new terminal
- WSL says 'virtualization is not enabled' -> Turn on virtualization (Intel VT-x / AMD-V) in the BIOS or UEFI settings
- A tool shows TOO OLD -> Update it (`winget upgrade --all`, `brew upgrade`) and run the check again

## Try it yourself
- Add a row for the AWS, Azure and Google Cloud CLIs as optional tools.
- Make the script print the full path of each tool with `shutil.which`.

## What this lab covers
Install every tool used in the course and prove with one script that each one is on your PATH and new enough.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Windows: WSL 2 and Ubuntu (admin terminal, then restart)
2. Windows: tools with winget
3. Windows: uv and Python
4. macOS: tools with Homebrew
5. Ubuntu / WSL: tools
6. Check everything

See `CHANGES.md` for what was corrected compared with the first version of these files.
