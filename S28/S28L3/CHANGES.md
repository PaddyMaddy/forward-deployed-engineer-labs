# Changes to these exercise files

- `COMMANDS.md`: `curl -i "http://127.0.0.1:8082/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_BusinessPartner?\$top=1"` is now `curl.exe -i 'http://127.0.0.1:8082/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_BusinessPartner?$top=1'`. Curl is Invoke-WebRequest in PowerShell 5.1, and \$ is not an escape there.
- `COMMANDS.md`: corrected; the corrected file is in this folder. PowerShell 5.1: curl.exe, $env: variables and single quotes around $top.
