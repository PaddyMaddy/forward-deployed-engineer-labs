---
id: RB-APP-002
title: Payroll export job failed
category: software
---
## Symptoms
The nightly payroll export ends with status FAILED and finance has no export file in the morning.

## Diagnosis
1. Open the export log and find the first record with an error.
2. Most failures are one employee record with a missing bank routing number.

## Remediation
Fix the failing record in the HR system, then rerun the export for the same business day.
No change request is needed: rerunning a scheduled job is a standard operation.
