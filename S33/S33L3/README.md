# Java 8 to Java 21 and Spring Boot 3 with OpenRewrite: Exercise Files

> These files were run end to end when this course was made (November 2026) with the versions listed under Prerequisites. Newer versions usually work; if a command or output looks different, check the tool's current documentation.

## What you'll practice
Do a large framework upgrade with deterministic recipes first, small reviewed commits, and AI only where the recipes stop.

## What's inside
| Folder / file | What it is |
|---|---|
| `starter/invoice-api/` | The Java 8 / Spring Boot 2.7 service |
| `final/invoice-api/` | The same service after the recipes and the fix |
| `rewrite.sh` | All recipe steps in order |
| `apply_agent_fix.py` | The one manual fix |
| `COMMANDS.md` | Every command shown in the video, in order |

## Prerequisites
- The lecture "AI-Assisted Modernization Tools: What They Do and Where They Fail"
- JDK 21+, Maven 3.9+, git

## Setup
1. Install a JDK 21+ (e.g. Eclipse Temurin 21 or 25) and Maven 3.9+.
2. The first OpenRewrite run downloads the recipes (a few hundred MB into ~/.m2).

## Steps (same order as the video)
1. Build the legacy service and commit it.
2. Run the Spring Boot 3.5 recipe and review the diff.
3. Run UpgradeToJava21, build, commit.
4. Run the Spring Boot 4.0 recipe; read the test failure; apply the fix; build; commit.
5. Compare your result with `final/`.

## Expected output
```
[WARNING] Changes have been made to pom.xml by:
[WARNING]     org.openrewrite.java.spring.boot3.UpgradeSpringBoot_3_4 ... UpgradeSpringBoot_3_0 ... JUnit4to5Migration ... UpgradeToJava17
[WARNING] Changes have been made to src/main/java/com/paddymaddy/invoices/TaxService.java by:
[WARNING]     ... org.openrewrite.staticanalysis.BigDecimalRoundingConstantsToEnums
...
(after UpgradeToJava21)   <java.version>21</java.version>   Tests run: 2, Failures: 0, Errors: 0, Skipped: 0   BUILD SUCCESS
(after UpgradeSpringBoot_4_0)  <version>4.0.10</version>   [ERROR] Tests run: 2, Failures: 0, Errors: 2
  Caused by: java.lang.ClassNotFoundException: org.springframework.boot.restclient.RestTemplateBuilder
(after the fix)  Tests run: 2, Failures: 0, Errors: 0, Skipped: 0   BUILD SUCCESS
```

## Troubleshooting
- The 4.0 recipe wrote an explicit <version> into a dependency (it varies between runs) -> Harmless; apply_agent_fix.py handles both forms
- Recipe changed the code but the parent version stayed 2.7.18 -> Run the recipe again (it needs Maven Central metadata to pick the newest 3.5.x) and check pom.xml before building
- Recipe 'not found' -> Pass -Drewrite.recipeArtifactCoordinates with the module that contains it (rewrite-spring, rewrite-migrate-java)
- Unsupported class file major version -> Run Maven with a JDK at least as new as the target (21)

## Try it yourself
- Your task from the video: reset to the legacy commit and run all three recipes without committing in between. Find the cause of the ClassNotFoundException in the one combined diff and note how long it took.
- Continue to Java 25 (LTS) with org.openrewrite.java.migrate.UpgradeToJava25.
- Run UpgradeSpringBoot_4_0 directly on the legacy commit and compare the diff.

## What this lab covers
Do a large framework upgrade with deterministic recipes first, small reviewed commits, and AI only where the recipes stop.

## How to run
Open a terminal in this folder and follow `COMMANDS.md` in order. The sections are:

1. Prepare
2. Upgrade, one commit per recipe (or run ../rewrite.sh in Git Bash)
3. Fix and commit

See `CHANGES.md` for what was corrected compared with the first version of these files.
