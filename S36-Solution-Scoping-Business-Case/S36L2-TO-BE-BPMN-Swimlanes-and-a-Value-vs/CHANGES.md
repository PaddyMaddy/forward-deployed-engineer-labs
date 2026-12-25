# Changes to these exercise files

- `COMMANDS.md`: `python tools/check_bpmn.py process/to_be_intake.bpmn` is now `python tools/check_bpmn.py --xsd xsd process/to_be_intake.bpmn`.
- `COMMANDS.md`: `python tools/validate_bpmn_xsd.py process/to_be_intake.bpmn (listed after the check)` is now `python tools/validate_bpmn_xsd.py process/to_be_intake.bpmn (listed first, once, before the check)`. Check_bpmn.py --xsd xsd needs the xsd folder, and validate_bpmn_xsd.py is the script that downloads the five OMG schema files into it.
- `tools/validate_bpmn_xsd.py`: corrected; the corrected file is in this folder.
- Sample email addresses of the team are replaced with example addresses.
