# Changes to these exercise files

- `COMMANDS.md`: `export AWS_ENDPOINT_URL=http://127.0.0.1:5000` is now `$env:AWS_ENDPOINT_URL="http://127.0.0.1:5000"   (bash form kept for macOS / Linux)`.
- `COMMANDS.md`: `export AWS_DEFAULT_REGION=us-east-1 AWS_ACCESS_KEY_ID=testing AWS_SECRET_ACCESS_KEY=testing` is now `$env:AWS_DEFAULT_REGION="us-east-1"; $env:AWS_ACCESS_KEY_ID="testing"; $env:AWS_SECRET_ACCESS_KEY="testing"`. PowerShell form.
- `COMMANDS.md`: `aws ec2 describe-subnets --filters Name=vpc-id,Values=<vpc-id> ...; python verify.py <vpc-id>` is now `the real VPC ID printed by network.py, copied from the JSON (n51) and pasted after Values= and after verify.py; a bash $VPC variable form added`. <vpc-id> is a placeholder: in PowerShell < is a redirection operator, so the line fails as written.
- `COMMANDS.md`: `Run them from the top folder of these exercise files.` is now `Run them from the project folder (the one with network.py); activate the venv in both terminals; AWS CLI v2 install link; --no-cli-pager hint`.
- `azure/vnet.sh`: `az network nat gateway create -g $RG -n natgw-paddymaddy-dev --public-ip-addresses pip-nat-dev   (pip-nat-dev never created; no az group create)` is now `az group create -n $RG -l $LOC (after RG= / LOC=); az network public-ip create -g $RG -n pip-nat-dev --sku Standard before the NAT gateway`.
- `COMMANDS.md`: `bash azure/vnet.sh` is now `bash azure/vnet.sh after az login, from bash (Cloud Shell / WSL / Git Bash); az group delete -n rg-paddymaddy-dev --yes --no-wait afterwards`.
