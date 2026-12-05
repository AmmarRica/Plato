# Deploy this app to Portainer now: builds the image on the server and redeploys its stack.
# Uses the shared deploy-all.ps1 in the parent "AI Applications" folder (same login, log and state
# as the 10-minute scheduled task).
#
#   .\deploy\deploy.ps1                       committed code
#   .\deploy\deploy.ps1 -IncludeUncommitted   also your unsaved-to-git edits (tracked files only)
#
# Log: ..\.deploy\deploy.log
param([switch]$IncludeUncommitted)

$ErrorActionPreference = 'Stop'
$appDir = Split-Path $PSScriptRoot -Parent
$app    = Split-Path $appDir -Leaf
$engine = Join-Path (Split-Path $appDir -Parent) 'deploy-all.ps1'
if (-not (Test-Path $engine)) { throw "Shared deploy script not found: $engine" }

$engineArgs = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $engine, '-Only', $app, '-Force')
if ($IncludeUncommitted) { $engineArgs += '-IncludeUncommitted' }

# The engine is written for PowerShell 7 (pwsh), like the scheduled task.
$pwsh = (Get-Command pwsh -ErrorAction SilentlyContinue).Source
if (-not $pwsh) { $pwsh = 'C:\Program Files\PowerShell\7\pwsh.exe' }
& $pwsh @engineArgs
exit $LASTEXITCODE
