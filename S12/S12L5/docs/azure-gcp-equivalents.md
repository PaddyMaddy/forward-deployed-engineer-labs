# The same AI service on Azure and Google Cloud

| Piece | AWS (this demo) | Azure | Google Cloud |
|---|---|---|---|
| Worker VM | EC2 t4g.small, Amazon Linux 2023, IMDSv2 only | Linux VM (B-series), Ubuntu 24.04 LTS | Compute Engine e2-small, Debian 13 |
| Identity of the VM | IAM role + instance profile | System-assigned managed identity + RBAC | Service account attached to the VM |
| Documents and summaries | S3, SSE-KMS, Block Public Access | Blob Storage, encryption at rest, public access off | Cloud Storage, uniform bucket-level access, public access prevention |
| Job queue + DLQ | SQS + redrive policy | Service Bus queue + dead-letter sub-queue | Pub/Sub subscription + dead-letter topic |
| Secrets | Secrets Manager (RDS-managed master password) | Key Vault | Secret Manager |
| PostgreSQL | RDS for PostgreSQL 18, private subnet | Azure Database for PostgreSQL flexible server, private access (VNet) | Cloud SQL for PostgreSQL, private IP |
| Admin access | Session Manager (no SSH port) | Azure Bastion | IAP TCP forwarding |
