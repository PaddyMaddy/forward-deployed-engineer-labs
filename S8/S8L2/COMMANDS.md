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
