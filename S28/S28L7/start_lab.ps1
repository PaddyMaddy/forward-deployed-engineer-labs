# Start the four local systems for the mini-lab in two background jobs (Windows PowerShell). Stop with: Get-Job | Stop-Job
Set-Location $PSScriptRoot
Start-Job -Name mocks { Set-Location $using:PSScriptRoot; python run_mocks.py }
Start-Job -Name soap  { Set-Location $using:PSScriptRoot; python legacy/soap_server.py --port 8085 }
Get-Job
