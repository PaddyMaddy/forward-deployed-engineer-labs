# The same capability through AWS Transform for mainframe

Status: the AWS Transform job is SIMULATED in this course (it needs an AWS account with AWS Transform access);
the package build and the comparison harness are real and run on any laptop.

## What AWS Transform for mainframe offers (checked 2026-11-30 against the AWS docs and announcements)
- Analysis, documentation generation, business logic extraction, decomposition, wave planning and refactoring of
  COBOL / PL/I workloads (JCL, CICS, BMS, Db2, VSAM) to Java; IaC templates for the target environment.
- Refactor, replatform and reimagine patterns in one service; AWS Blu Insights became "AWS Transform for mainframe
  refactor" (March 2026); code transformation is offered at no cost.
- Reimagine (December 2025): AI-driven redesign (for example batch to real-time); a traceable reimagine workflow from
  assessment to code (June 2026) that feeds requirements to IDEs through MCP.
- Automated testing: test plan generation, test data collection scripts (JCL) and test automation scripts.
- Work happens in jobs inside an AWS Transform workspace; the agent asks questions and waits for human approval of
  intermediate results (for example decomposition or wave planning). Inputs come from Amazon S3.

## Steps in the demo
| # | Step | Real or simulated |
|---|---|---|
| 1 | `python transform/build_input_package.py` builds the source zip (7 files + manifest) | real |
| 2 | Upload to S3, create a workspace and a mainframe modernization job, paste transform/job-objective.md | SIMULATED |
| 3 | Review analysis, documentation and extracted business logic; compare with docs/06 (our BR-1 to BR-6) | SIMULATED |
| 4 | Approve decomposition; run refactor; download the generated Java project and build it | SIMULATED |
| 5 | `python transform/compare_impl.py --impl "transform-java=bash run_intcalc.sh"` | harness real; the Java row needs your Transform output |

## How to judge the results (fill the Transform row with your own run)
| Criterion | Python rebuild (ours) | AWS Transform refactor (Java) |
|---|---|---|
| Same output as legacy (compare_impl.py) | IDENTICAL | your result |
| Truncation of interest kept (BR-1) | yes, tested | check the generated arithmetic |
| Readability for the client's team | idiomatic Python, 1 module | generated Java: review |
| Effort for 1 program | about 2 days incl. tests | minutes to generate, days to review and test |
| Fits 44 programs? | no: one capability at a time | yes: built for whole estates |

Conclusion for the client: use Transform for the estate-wide analysis, documentation and bulk refactor; rebuild by
hand only the capabilities the business wants to change often (like interest). Both are held to the same golden tests.
