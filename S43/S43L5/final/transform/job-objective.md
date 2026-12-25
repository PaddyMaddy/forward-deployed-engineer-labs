# AWS Transform for mainframe: job objective (typed into the job chat)

Modernize the monthly interest calculation of the CardDemo application (program CBACT04C, job INTCALC, step STEP15)
from the package in s3://<your-transform-input-bucket>/carddemo/carddemo-intcalc-src.zip.
1. Analyze the code and list dependencies (copybooks, files, JCL).
2. Generate technical documentation and extract the business logic of CBACT04C, with line references.
3. Generate a test plan from the business logic.
4. Refactor CBACT04C to Java. Keep the exact arithmetic of COMPUTE statements (no rounding unless the COBOL rounds).
Ask me before changing the decomposition or wave plan.
