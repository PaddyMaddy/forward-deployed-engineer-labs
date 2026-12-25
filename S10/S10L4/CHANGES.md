# Changes to these exercise files

- `COMMANDS.md`: `cp secrets/partner.example.json secrets/partner.json` is now `Copy-Item secrets\partner.example.json secrets\partner.json`. Cp is not available in Windows PowerShell (it is an alias with different behaviour); use Copy-Item.
- `COMMANDS.md`: `curl -s -X POST http://127.0.0.1:9010/oauth/token -d grant_type=client_credentials -d client_id=paddymaddy-integration -d client_secret=sample-secret-v1` is now `curl.exe -s -X POST http://127.0.0.1:9010/oauth/token -d grant_type=client_credentials -d client_id=paddymaddy-integration -d client_secret=sample-secret-v1`. In PowerShell curl is an alias of Invoke-WebRequest; curl.exe is the real curl.
