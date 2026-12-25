# CSV, JSON, Parquet and Incremental Loads with CDC: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. Run

```bash
python formats.py
python pandas_version.py
python object_store.py
python incremental.py
pytest -q
```

## 2. Real S3 (your own account; costs a few cents)

```bash
aws configure sso
AWS_PROFILE=<your-profile> python object_store.py
aws s3 ls s3://paddymaddy-lake/raw/tickets/ --recursive
```

## 3. Azure Blob variant

```bash
az login
az storage container create --account-name <your-account> --name raw --auth-mode login
az storage blob upload-batch --account-name <your-account> --destination raw --source lake/tickets --auth-mode login
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `python formats.py (any script printing the polars table)`: `set PYTHONUTF8=1 (or $env:PYTHONUTF8='1') before running`. On Windows the default console code page cp1252 raises UnicodeEncodeError printing the polars table borders; PYTHONUTF8=1 fixes it.
