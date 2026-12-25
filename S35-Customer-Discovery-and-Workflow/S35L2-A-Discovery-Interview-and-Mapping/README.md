# A Discovery Interview and Mapping the Nouns and Verbs: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match the interview templates and simulated client sessions as they looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Run discovery like an FDE: interview, shadow, then capture stakeholders, personas, jobs to be done and the domain's nouns and verbs, including the rules nobody wrote down.

## What's inside
| Folder / file | What it is |
|---|---|
| `ENGAGEMENT.md` | The sample client and project |
| `starter/` | Interview guide, shadowing log, persona template and empty CSVs |
| `sessions/` | Notes from the (simulated) sessions |
| `analysis/` | Stakeholders, personas, nouns, verbs, tacit rules, generated glossary and map |
| `tools/` | discovery_check.py |
| `test_discovery.py` | Tests |
| `requirements.txt` | Packages |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Customer Discovery: Interviews, Shadowing, Personas and Stakeholders" (discovery theory)

## Setup
1. Open a terminal in this folder.
2. Create and activate a virtual environment: `uv venv` then `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (macOS / Linux).
3. Install the packages: `uv pip install -r requirements.txt` (or `pip install -r requirements.txt`).

## Steps (same order as the video)
1. Read the interview guide.
2. Read the interview notes: compare the request with what was heard.
3. Read the shadowing log and mark tacit rules.
4. Fill the stakeholder, noun and verb CSVs.
5. Run discovery_check.py and open the map.
6. Run `pytest -q`.

## Expected output
```
$ python tools/discovery_check.py analysis
10 stakeholders, 16 nouns, 14 verbs
  manage closely  Jordan Lee (sample), Alex Rivera (sample)
  keep satisfied  Casey Nguyen (sample), Sam Carter (sample)
  keep informed   Chris Walker (sample), Dana Kim (sample), Dr. Robin Hart (sample), Riley Bennett (sample), Jamie Foster (sample)
  monitor         Avery Collins (sample)
7 tacit rules:
  - check completeness (Intake specialist): The medical-records rule on the printed checklist is out of date
  - reject provisional (Intake specialist): Three hospitals (sample) send estimate statements; ask for the itemized bill
  - apply rider (Intake specialist): Check the employer rider for out-of-network coverage on CMH-GRP plans
  - match member (Intake specialist): Name variations are matched by member id and date of birth
  - check duplicate (Intake specialist): Repeat senders often send the same claim by fax and by mail
  - key (Intake specialist): Key the bill amount net of non-covered charges (claims examiners correct gross amounts)
  - approve high value (Intake team lead): shadowing 2026-12-08
wrote glossary.md and noun_verb_map.mmd
$ pytest -q
3 passed
```

## Troubleshooting
- noun ... is not in nouns.csv -> Spell nouns exactly the same in both CSVs; separate several nouns with ';'
- Map shows boxes but no arrows -> Check the nouns column of verbs.csv

## Try it yourself
- Your task from the video: rewrite the two leading questions from the video as questions about a real event. Then add one new tacit rule from the shadowing log to `verbs.csv`, quote any field with a comma, and run the check again.
- Interview a colleague about a process you know (15 minutes) with the guide and build their nouns and verbs.
- Add a verb 'escalate' for the team lead and run the checker.

## What this lab covers
Run discovery like an FDE: interview, shadow, then capture stakeholders, personas, jobs to be done and the domain's nouns and verbs, including the rules nobody wrote down.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Check the discovery artifacts
2. Tests

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- Live interview with client people cannot be held
- Same
- Three hours shadowing a specialist cannot be held
- Live meeting with the insurer's IT people cannot be held
- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
