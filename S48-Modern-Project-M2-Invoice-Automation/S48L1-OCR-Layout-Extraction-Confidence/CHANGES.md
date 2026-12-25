# Changes to these exercise files

- `COMMANDS.md`: `uv venv && source .venv/bin/activate` is now `uv venv; .venv\Scripts\activate`.
- `COMMANDS.md`: `export DOCINTEL_ENDPOINT=https://<your-resource>.cognitiveservices.azure.com DOCINTEL_KEY=<your key>` is now `$env:DOCINTEL_ENDPOINT="https://<your-resource>.cognitiveservices.azure.com"; $env:DOCINTEL_KEY="<your key>"`.
- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them from the project folder (the final folder, where app, scripts and tests are).`. Section 1 itself starts with cd final; the app package and scripts\make_samples.py are inside final.
