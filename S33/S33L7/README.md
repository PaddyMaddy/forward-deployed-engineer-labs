# Build, CVE-Scan, Equivalence-Test and Deploy the Upgraded App: Exercise Files

> **Please read first.** These exercise files were prepared for this demo in a lab setup, using fictional sample data. They match GitHub Actions and Azure Container Apps as it looked when this course was made (November 2026). Software tools change their screens, menus, features and plans often, so some steps or files may not work exactly as shown if your version or the tool's interface has changed. If something looks different, follow the idea of the step and check the tool's current help pages. AI tools also word their answers differently on every run, so your results won't match the samples word for word.

## What you'll practice
Turn 'the AI upgraded it' into evidence: same answers, fewer vulnerabilities, a gated pipeline and a rollback.

## What's inside
| Folder / file | What it is |
|---|---|
| `invoice-api/` | Upgraded service (from the lecture "Java 8 to Java 21 and Spring Boot 3 with OpenRewrite") with Dockerfile |
| `legacy/invoice-api/` | The legacy service, for comparison |
| `equivalence_test.py, cases.json` | Request-by-request comparison |
| `scan_compare.py` | Compares two Trivy reports |
| `.github/workflows/ci.yml` | CI workflow |
| `deploy/` | Deployment and rollback |
| `run_checks.sh` | All local checks |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "Java 8 to Java 21 and Spring Boot 3 with OpenRewrite"
- The lecture "Parallel Run, Equivalence Checks and Traffic Shifting" (equivalence checks)
- Docker

## Setup
1. JDK 21+, Maven 3.9+, Docker, Python 3.13 with `pip install -r requirements.txt`.

## Steps (same order as the video)
1. Build both versions.
2. Run both and the equivalence test.
3. Scan both jars and compare.
4. Build and run the image; test it too.
5. Read the CI workflow and the deployment notes.

## Expected output
```
SAME  list customer 1000100      legacy 200  new 200
SAME  list customer 1000101      legacy 200  new 200
SAME  list unknown customer      legacy 200  new 200
SAME  one invoice (Texas tax)    legacy 200  new 200
SAME  one invoice (Washington tax) legacy 200  new 200
SAME  missing invoice            legacy 404  new 404
SAME  missing parameter          legacy 400  new 400
SAME  create valid invoice       legacy 201  new 201
SAME  create invalid invoice     legacy 400  new 400
9 same, 0 different

before  CRITICAL  10  HIGH  44   top: org.apache.tomcat.embed:tomcat-embed-core (26), org.springframework:spring-webmvc (5), com.fasterxml.jackson.core:jackson-databind (4)
after   CRITICAL   0  HIGH   0   top: -

image paddymaddy/invoice-api:2.0.0 (ubuntu 26.04): 0 HIGH/CRITICAL; app/app.jar: 0
```

## Troubleshooting
- DIFF on error responses only -> Error JSON shape can change between framework versions: decide per field whether clients depend on it, then ignore or fix
- Trivy cannot download its database -> Behind a proxy pass HTTPS_PROXY into the container; or use --offline-scan with a pre-downloaded DB
- Container exits with exit code 137 -> Not enough memory: give Docker 2 GB or lower MaxRAMPercentage

## Try it yourself
- Your task from the video: change the rounding in the upgraded `TaxService` from HALF_UP to HALF_EVEN, predict which cases differ, rebuild and run the equivalence test. Add a tenth case to `cases.json` that catches a rounding change, then put the rounding back.
- Add the image scan to ci.yml as a second gate.
- Record the legacy responses once (golden_http.py in the lecture "Upgrade a Legacy App with an AI Agent, Prove Nothing Changed") so CI does not need the legacy build.

## What this lab covers
Turn 'the AI upgraded it' into evidence: same answers, fewer vulnerabilities, a gated pipeline and a rollback.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Everything locally
2. Step by step
3. 2b. Step by step in Windows PowerShell (as in the video)

## Note about the video
In the video, some steps are shown as pre-recorded simulations because they need accounts, paid resources, live services or other people. The commands in `COMMANDS.md` are the same. Simulated in the video:

- GitHub Actions run and Azure Container Apps need a GitHub repository with Actions and paid Azure resources plus a registry

See `CHANGES.md` for what was corrected compared with the first version of these files.
