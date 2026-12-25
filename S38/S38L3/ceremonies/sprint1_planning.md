# CP Sprint 1 planning (Jan 11, 2027, 10:00-12:00, sample session)

**Sprint goal:** "A real past claim goes in by email and comes out as validated JSON with confidence and pages."

## Capacity
| Person | Role | Days available (of 10) | Notes |
|---|---|---|---|
| Paddy | Lead FDE | 9 | 1 day for the architecture board |
| Lena (sample) | FDE, PaddyMaddy | 9 | - |
| Marcus (sample) | QA engineer, PaddyMaddy | 8 | 1 day leave |
| Chris Walker (sample) | Product owner proxy (CMH) | 3 | Backlog questions, review |

26 developer days x focus factor 0.7 = 18.2 ideal days; first sprint, so we assume 1.4 points per ideal day: about 25 points.

## Committed (25 points) and stretch (3 points)
| Key | Story | Points |
|---|---|---|
| CP-6 | Ingest the claims mailbox through Graph delta | 5 |
| CP-8 | Store PDFs once with sha256 | 2 |
| CP-9 | Classify documents | 5 |
| CP-10 | Run OCR in the CMH tenant | 5 |
| CP-11 | Extract fields with prompt v3 and schema validation | 8 |
| CP-14 (stretch) | Export the golden set from the labelling sheet | 3 |

Definition of done: code reviewed, tests in CI, deployed to dev, acceptance criteria shown to the product owner proxy,
no new personal data in logs.
