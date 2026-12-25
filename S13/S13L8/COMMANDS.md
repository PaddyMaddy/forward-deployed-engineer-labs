# Terraform Modules, Variables, State and Environments: Commands

Every command shown in the video, in order. Run them from the top folder of these exercise files.

## 1. State bucket (once per account)

```bash
cd terraform/bootstrap
terraform init
terraform apply
```

## 2. Module test (no AWS calls: mocked provider)

```bash
cd terraform/modules/network
terraform init
terraform test
```

## 3. dev

```bash
cd terraform/envs/dev
terraform init
terraform fmt -check -recursive ../..
terraform validate
terraform plan -out=tfplan
terraform apply tfplan
terraform state list
terraform state show 'module.network.aws_subnet.this["data-0"]'
terraform output
```

## 4. prod

```bash
cd terraform/envs/prod
terraform init
terraform plan -out=tfplan
```

## 5. Clean up dev

```bash
cd terraform/envs/dev
terraform destroy
```

## 6. Offline checks

```bash
pytest -q
```

## 7. Practice without an AWS account (moto_server, a local AWS emulator)

```bash
pip install "moto[server]" ; moto_server -p 5000   # in a second terminal
export AWS_ENDPOINT_URL=http://localhost:5000 AWS_ACCESS_KEY_ID=testing AWS_SECRET_ACCESS_KEY=testing AWS_REGION=us-east-1
# then run the blocks above in the same terminal; if a bucket or account-id host such as paddymaddy-terraform-state.localhost does not resolve on your PC, add it to your hosts file pointing at 127.0.0.1
```

## Corrections (use these instead)

These replace the matching commands above, for Windows PowerShell and for the current tool versions.

- Instead of `export AWS_ENDPOINT_URL=http://localhost:5000 ... (bash)`: `$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"; $env:AWS_REGION="us-east-1"; $env:AWS_ACCESS_KEY_ID="testing"; $env:AWS_SECRET_ACCESS_KEY="testing" ; also $env:AWS_ENDPOINT_URL_S3_CONTROL="http://localhost.localstack.cloud:5000"`. PowerShell syntax; an IP address avoids editing the hosts file, and S3 Control needs a name that accepts the account-id prefix.
