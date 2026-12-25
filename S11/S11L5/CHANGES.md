# Changes to these exercise files

- `COMMANDS.md`: `openssl rand -base64 32   # paste into SESSION_SECRET in .env.local` is now `$s = openssl rand -base64 32; (Get-Content .env.example) -replace '^SESSION_SECRET=.*', "SESSION_SECRET=$s" | Set-Content .env.local`.
- Sample email addresses of the team are replaced with example addresses.
