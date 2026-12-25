# Core services: AWS, Azure and Google Cloud names for the same job

Checked December 2026. Cloud names change often: recheck this map before every engagement.

| Job | AWS | Azure | Google Cloud |
|---|---|---|---|
| Separate environments / billing | Accounts in AWS Organizations | Subscriptions (management groups) | Projects (folders) |
| Group one app's resources | Tags + Resource Groups | Resource groups + tags | Labels |
| Virtual machines | EC2 | Virtual Machines | Compute Engine |
| Object storage | S3 | Blob Storage | Cloud Storage |
| Managed PostgreSQL | RDS / Aurora PostgreSQL | Azure Database for PostgreSQL flexible server | Cloud SQL / AlloyDB |
| Message queue | SQS | Service Bus queues / Storage queues | Pub/Sub |
| Secrets | Secrets Manager | Key Vault | Secret Manager |
| Configuration | Systems Manager Parameter Store / AppConfig | App Configuration | Parameter Manager |
| Identity for workloads | IAM roles | Managed identities | Service accounts |
| Serverless containers | ECS on Fargate / Amazon ECS Express Mode (App Runner is closed to new customers) | Container Apps | Cloud Run |
| Hosted LLMs | Amazon Bedrock | Microsoft Foundry (Azure OpenAI) | Gemini Enterprise Agent Platform (formerly Vertex AI) |
