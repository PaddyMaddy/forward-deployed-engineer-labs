# CardDemo modernization engagement (Harbor Card Services, sample client)

A complete, small modernization project run the way a forward deployed engineer runs one: discovery, inventory and
business rules, characterization tests, a rebuilt capability, data migration with reconciliation, strangler routing
and a parallel run, the same capability through AWS Transform for comparison, an AI assistant for operations staff,
and a handover pack.

The legacy application is AWS CardDemo (open source, Apache-2.0), downloaded with `tools/get_carddemo.py`. The interest
batch we modernize is our own GnuCOBOL rebuild of CardDemo's documented interest rules (`legacy/`), so it runs on a
laptop; CardDemo itself needs a mainframe or an emulator to run.

| Folder | What |
|---|---|
| `docs/` | Engagement documents, numbered in the order they are written |
| `tools/` | Download, scan, inventory, run-the-legacy and compare scripts |
| `legacy/` | INTCALC batch (COBOL), copybooks, sample data |
| `service/` | The modernized interest capability (Python) |
| `tests/` | Characterization and unit tests |

Sample data only: Harbor Card Services is a sample client; account and card numbers are made up.
