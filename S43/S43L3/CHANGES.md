# Changes to these exercise files

- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them inside the final/ folder of these exercise files (cd final). The commands are bash commands (Linux, macOS, or Ubuntu in WSL on Windows, as in the video).`. The exercise top folder holds only starter/, final/, README.md and COMMANDS.md: tools/run_legacy.sh, service/ and legacy/ are not there, and starter/ (the previous lecture's final) has no legacy/, service/ or tools/run_legacy.sh.
- `COMMANDS.md`: corrected; the corrected file is in this folder. Uvicorn, curl's server and pytest need the packages in requirements.txt, and run_legacy.sh needs cobc on the PATH; the README's setup is spread over five steps and per OS.
- `COMMANDS.md`: corrected; the corrected file is in this folder.
- `COMMANDS.md`: `curl http://127.0.0.1:9961/accounts/101/interest-preview` is now `curl -s http://127.0.0.1:9961/accounts/101/interest-preview | python -m json.tool   (in a second terminal; Windows PowerShell 5.1: curl.exe)`.
- `COMMANDS.md`: `(no note on the break-it step)` is now `In service/interest.py replace ROUND_DOWN with ROUND_HALF_UP (both places: the import and the quantize), run the two commands again, then put ROUND_DOWN back.`.
- `COMMANDS.md`: `pytest -q` is now `pytest -q   (10 passed with GnuCOBOL; without it 9 passed, 1 skipped)`.
