# An HLD with NFRs, AI, Data, Security and Observability Layers: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match Diagramming tool as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Write a high-level design an enterprise architecture board will accept: measurable non-functional requirements, clear layers, AI, data, security and observability, and diagrams that match the text.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client and project used in sections 34-40 |
| `starter/hld/` | Blank HLD template to fill in |
| `hld/` | The finished ClaimPilot HLD |
| `diagrams/` | Layout JSON and the generated draw.io file |
| `tools/` | make_drawio.py and check_hld.py |
| `test_hld.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "High-Level Design for AI Systems: From Requirements to Architecture" (HLD theory)
- Python 3.13 for the check script

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).
4. Install draw.io desktop (or use app.diagrams.net) and a Mermaid preview extension for VS Code.

## Steps (same order as the video)
1. Read ENGAGEMENT.md.
2. Run the checker on the blank template and read what it reports.
3. Write the NFRs first: each needs a number and a verification method.
4. Draw the layers in Mermaid, then fill the component table.
5. Generate and open the draw.io diagram.
6. Run the checker until it prints OK, then `pytest -q`.

## Expected output
```
$ python tools/check_hld.py starter/hld/HLD_template.md
FAIL 2 NFRs, 0 components, 0 NFRs traced
  - NFR-01: target has no number ('empty')
  - NFR-01: no verification method
  - NFR-02: target has no number ('empty')
  - NFR-02: no verification method
  - NFR-01: not traced to a component
  - NFR-02: not traced to a component
$ python tools/make_drawio.py diagrams/hld_layout.json diagrams/claimpilot_hld.drawio
wrote diagrams/claimpilot_hld.drawio
$ python tools/check_hld.py hld/ClaimPilot_HLD.md diagrams/claimpilot_hld.drawio
OK   13 NFRs, 31 components, 13 NFRs traced
$ pytest -q
4 passed
```

## Troubleshooting
- check_hld says a component is not in the Mermaid diagram -> Mermaid node ids drop the hyphen: component AP-03 is node AP03
- draw.io opens an empty page -> Open the .drawio file itself (File > Open), not the layout JSON

## Try it yourself
- Add NFR-14 for accessibility of the review workbench (WCAG 2.2 AA) with a verification method, and trace it.
- Add a phase-2 claimant portal flow to the diagram and the component table.

## What this lab covers
Write a high-level design an enterprise architecture board will accept: measurable non-functional requirements, clear layers, AI, data, security and observability, and diagrams that match the text.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Check the template (shows what is missing)
2. Build the draw.io file and check the HLD
3. Run the tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
