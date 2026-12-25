# Evals and Observability for the Cross-System Agent: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.
Windows PowerShell versions (the video's terminal); macOS / Linux bash forms follow where they differ.

## 1. Trace one question

```powershell
$env:ALLOW_WRITES="true"; python -m agent.show_trace "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?" --approve Maddy
python -m agent.show_trace "Is there a ticket for order 9999?"
```
bash: `ALLOW_WRITES=true python -m agent.show_trace "Acme Retail (sample) says order 5001 has not shipped. Why, and is there a ticket?" --approve Maddy`

## 2. Evals

```powershell
python -m evals.run_evals
```

## 3. Send to Langfuse (needs an account)

```powershell
$env:LANGFUSE_PUBLIC_KEY="..."; $env:LANGFUSE_SECRET_KEY="..."; $env:LANGFUSE_BASE_URL="https://cloud.langfuse.com"
python -m evals.run_evals
```
bash: `export LANGFUSE_PUBLIC_KEY=... LANGFUSE_SECRET_KEY=... LANGFUSE_BASE_URL=https://cloud.langfuse.com`

## 4. Tests

```powershell
pytest -q
```
