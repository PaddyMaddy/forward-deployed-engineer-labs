# Windows version of setup_db.sh: database, roles, policies and sample rows.
# Uses psql if it is installed; otherwise the psql inside the Docker container pm-helpdesk-db.
Set-Location $PSScriptRoot
$user = 'postgres'; if ($env:PGUSER) { $user = $env:PGUSER }
$docker = -not (Get-Command psql -ErrorAction SilentlyContinue)
function Invoke-Sql([string[]]$a) {
  if ($docker) { docker exec pm-helpdesk-db psql -U $user @a } else { psql -U $user @a }
  if ($LASTEXITCODE -ne 0) { throw 'psql failed' }
}
Invoke-Sql @('-q','-v','ON_ERROR_STOP=1','-d','postgres','-c','DROP DATABASE IF EXISTS helpdesk','-c','DROP ROLE IF EXISTS pm_app','-c','DROP ROLE IF EXISTS pm_svc_reporting','-c','DROP ROLE IF EXISTS pm_owner','-c','CREATE DATABASE helpdesk')
foreach ($f in '01_schema.sql','02_policies.sql','03_seed.sql') {
  $path = "db/$f"
  if ($docker) { docker cp $path "pm-helpdesk-db:/tmp/$f"; $path = "/tmp/$f" }
  Invoke-Sql @('-q','-v','ON_ERROR_STOP=1','-d','helpdesk','-f',$path)
}
Write-Host 'helpdesk database ready'
