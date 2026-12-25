# Upgrade a Legacy App with an AI Agent, Prove Nothing Changed: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match OpenRewrite and an AI coding agent as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Run a complete, evidence-based upgrade: golden master, recipes, agent fix, proof, and a CVE comparison.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/invoice-api/` | The legacy service |
| `upgrade_and_prove.sh` | The whole lab |
| `rewrite.sh` | OpenRewrite steps |
| `apply_agent_fix.py` | The agent's fix, as a script |
| `golden_http.py, equivalence_test.py, cases.json` | Golden master over HTTP |
| `scan_compare.py` | CVE comparison |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lectures "Java 8 to Java 21 and Spring Boot 3 with OpenRewrite", "Build, CVE-Scan, Equivalence-Test and Deploy the Upgraded App"

## Setup
1. JDK 21+, Maven 3.9+, git, Python 3.13 with `pip install -r requirements.txt`; Docker for the scans (optional).

## Steps (same order as the video)
1. Run `bash upgrade_and_prove.sh` and read each section.
2. Open the git history of work/invoice-api.
3. Change a tax rate in the upgraded code and run `python golden_http.py check ...` to see the proof fail.

## Expected output
```
== 1. golden master of the legacy API
recorded 9 responses from http://127.0.0.1:8080 -> golden/responses.json
== 2. OpenRewrite
== 1. Spring Boot 2.7 -> 3.5 (javax -> jakarta, JUnit 4 -> 5, Java 17)
[WARNING] Changes have been made to pom.xml / TaxService.java / InvoiceController.java / Invoice.java / InvoiceApiTest.java
Tests run: 2, Failures: 0, Errors: 0, Skipped: 0   BUILD SUCCESS
== 2. Java 17 -> 21
Tests run: 2, Failures: 0, Errors: 0, Skipped: 0   BUILD SUCCESS
== 3. Spring Boot 3.5 -> 4.0 (3.5 open-source support ended 2026-06-30)
[ERROR] Tests run: 2, Failures: 0, Errors: 2   BUILD FAILURE
Build or tests fail: fix them (by hand or with your AI agent), then commit
== 3. agent fix + build
added spring-boot-restclient (test scope)
== 4. prove nothing changed
checked 9 requests against golden/responses.json: 0 differences
== 5. CVE scan before/after (Docker)
before  CRITICAL  10  HIGH  44   top: org.apache.tomcat.embed:tomcat-embed-core (26), org.springframework:spring-webmvc (5), com.fasterxml.jackson.core:jackson-databind (4)
after   CRITICAL   0  HIGH   0   top: -
<sha> Spring Boot 4.0 + test dependency fix
<sha> OpenRewrite: Java 21
<sha> OpenRewrite: Spring Boot 3.5
<sha> legacy: Java 8, Spring Boot 2.7
```

## Troubleshooting
- Port 8080 in use -> Stop other services or change the ports in the script
- Golden check fails -> Read the differing request: decide whether it is a real change or a field to ignore

## Try it yourself
- Your task from the video: add two cases to `cases.json` (an invoice in Oregon and a request with a malformed date), record a new golden master from the legacy commit and run the check again. Then write a one-page upgrade report.
- Add a case with a different state and record again.
- Run the same proof against the Docker image from the lecture "Build, CVE-Scan, Equivalence-Test and Deploy the Upgraded App".

## What this lab covers
Run a complete, evidence-based upgrade: golden master, recipes, agent fix, proof, and a CVE comparison.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Everything
2. Golden master by hand

See `CHANGES.md` for what was corrected compared with the first version of these files.
