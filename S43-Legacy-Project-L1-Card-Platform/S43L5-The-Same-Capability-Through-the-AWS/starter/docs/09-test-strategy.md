# Test strategy for the interest capability

| Layer | What it proves | Where |
|---|---|---|
| Characterization (golden master) | The new service produces the same transactions and account updates as the legacy batch, field by field (timestamps masked) | tests/test_characterization.py, tests/golden/ (real GnuCOBOL output) |
| Business-rule unit tests | Each rule BR-1 to BR-5 on purpose-built cases, including the edge cases | tests/test_rules.py |
| API tests | The preview explains the same numbers to staff | tests/test_api.py |
| Parallel run (later) | Old and new agree on a full cycle of masked production data | tools/parallel_run.py |

Rules for the golden files: they are regenerated ONLY from the legacy batch (`bash tools/run_legacy.sh`), never from
the new code, and every change to them is reviewed like a code change.
