# Assessing and Upgrading the Java 8 App with OpenRewrite and AI: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match OpenRewrite, Maven/Gradle, GitHub Copilot modernization as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Assess a legacy Java app with evidence, pin its behavior with golden-master tests, upgrade it with deterministic recipes in small reviewed commits, use AI only for the leftovers, and prove the result.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/` | Where the demo starts: the download script, notices and requirements |
| `final/` | Everything at the end of the demo: assessment, golden master, recipes, scripts and tests |
| `final/rewrite.yml` | Our three OpenRewrite recipes |
| `final/upgrade.sh` | Runs, builds, tests and commits each step |
| `final/characterize.py` | Golden-master tests over HTTP |
| `final/THIRD_PARTY_NOTICES.md` | Spring PetClinic license and attribution |
| `COMMANDS.md` | Every command shown in the video, in order |
| `model-answer/` | One way to solve the task at the end of the video |

## Prerequisites
- The lectures "Golden-Master Tests and Seams on Legacy Code" (golden-master tests), "Java 8 to Java 21 and Spring Boot 3 with OpenRewrite" (OpenRewrite basics)
- JDK 21+, Maven 3.9+, git, Python 3.13+, Docker (for the Java 8 baseline)
- bash (macOS / Linux; Git Bash or WSL on Windows)

## Setup
1. Install JDK 21+ (e.g. Eclipse Temurin 21 or 25), Maven 3.9+, git, Python 3.13+ and Docker.
2. Work in a copy of `final/` (or build it up from `starter/`). `python get_petclinic.py` downloads PetClinic (Apache-2.0); add `--git` to clone instead of the zip.
3. The first OpenRewrite run downloads the recipe modules into ~/.m2 (a few hundred MB).

## Steps (same order as the video)
1. Download and assess.
2. Build the legacy jar and run it on Java 8 in Docker; record the golden master (start the app fresh before recording or checking: the cases create an owner).
3. Run `upgrade.sh 1`, review the diff, then steps 2 and 3.
4. Fix the Gradle build with `apply_agent_fix.py`, run its tests and commit.
5. Run the upgraded jar and check the golden master: 16/16 unchanged.

## Expected output
```
verified: 109 files, tree sha256 aedce990e942c98a... (commit 9ecdc11)
spring_boot      2.7.3
oss_end          2023-06-30
out_of_support   True
java             1.8
javax_to_move    50
javax_files      18
renamed          ['mysql:mysql-connector-java']
builds           ['pom.xml', 'build.gradle']
recorded 16 cases from http://127.0.0.1:9901 -> golden/legacy-java8.json
== step 1: com.paddymaddy.petclinic.Step1SpringBoot35
 21 files changed, 89 insertions(+), 70 deletions(-)
[INFO] Tests run: 41, Failures: 0, Errors: 0, Skipped: 1
committed: OpenRewrite step 1: Spring Boot 3.5, Java 17, jakarta, JUnit 5
== step 2: com.paddymaddy.petclinic.Step2Java21
 7 files changed, 26 insertions(+), 21 deletions(-)
committed: OpenRewrite step 2: Java 21
== step 3: com.paddymaddy.petclinic.Step3SpringBoot4
 13 files changed, 58 insertions(+), 39 deletions(-)
committed: OpenRewrite step 3: Spring Boot 4
(./gradlew compileJava before the fix)  error: package jakarta.persistence does not exist
petclinic/build.gradle: Spring Boot plugin 4.2.0, Java 21 toolchain, webmvc starter, mysql-connector-j, jakarta.xml.bind, Boot 4 test starters
(./gradlew test after the fix)  41 tests, 1 skipped, 0 failures
SAME  home                   GET  /
...
SAME  vets-json              GET  /vets
...
16/16 cases unchanged
```

## Troubleshooting
- `[ERROR] Failed to perform fetch ... Invalid remote: origin` during builds -> Harmless: PetClinic's git-commit-id plugin looks for a remote; the local repo has none
- `DIFF new-owner ... expected /owners/11 got /owners/12` -> The app was not fresh: the cases create an owner. Restart the app before record or check
- `UNEXPECTED CONTENT` from get_petclinic.py -> The download is not the pinned commit: delete petclinic/ and retry, or use --git
- Unsupported class file major version -> Run Maven with JDK 21 or newer

## Try it yourself
- Add a fourth recipe step to Java 25 (UpgradeToJava25) and run the golden master again.
- Add golden cases for editing a pet and adding a visit.

## What this lab covers
Assess a legacy Java app with evidence, pin its behavior with golden-master tests, upgrade it with deterministic recipes in small reviewed commits, use AI only for the leftovers, and prove the result.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Download and assess
2. Golden master of the legacy app on Java 8
3. Upgrade with OpenRewrite, one commit per step
4. The leftover: the Gradle build
5. Prove nothing changed (two terminals)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- A step that needs an account, a paid resource, a live service or other people that are not part of the exercise files

See `CHANGES.md` for what was corrected compared with the first version of these files.
