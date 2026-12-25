# Changes to these exercise files

- `COMMANDS.md`: `pip install "moto[server]" && moto_server -p 5000` is now `pip install "moto[server]" ; moto_server -p 5000`. PowerShell 5.1 has no &&.
- `terraform/.gitignore`: `(no tfplan entry)` is now `add a line: tfplan`.
- `COMMANDS.md`: corrected; the corrected file is in this folder. PowerShell syntax; an IP address avoids editing the hosts file, and S3 Control needs a name that accepts the account-id prefix.
- `terraform state show`: `'module.network.aws_subnet.this["data-0"]'` is now `'module.network.aws_subnet.this[\"data-0\"]'`. PowerShell 5.1 strips inner quotes.
