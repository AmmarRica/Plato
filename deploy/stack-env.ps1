# One-time: give the running Plato stack its Aiden settings.
# Sends deploy\portainer-stack.yml (which passes AIDEN_URL / AIDEN_TOKEN to the container) to the
# existing Portainer stack "plato", with AIDEN_URL and AIDEN_TOKEN taken from Plato's .env.
# Other variables Portainer already has (e.g. ANTHROPIC_API_KEY) are kept. Values are never printed.
# The Portainer login comes from portainer.txt next to deploy-all.ps1, like a normal deploy.
#
#   .\deploy\stack-env.ps1          then the stack restarts with the image already built
$ErrorActionPreference = 'Stop'
$appDir    = Split-Path $PSScriptRoot -Parent
$root      = Split-Path $appDir -Parent
$portainer = 'http://192.168.0.125:9000/api'
$stackName = 'plato'

function Read-KeyValues([string]$Path) {
    $out = @{}
    if (Test-Path $Path) {
        foreach ($l in Get-Content $Path) {
            if ($l -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$') { $out[$Matches[1]] = $Matches[2].Trim().Trim('"').Trim("'") }
        }
    }
    $out
}
$dotenv = Read-KeyValues (Join-Path $appDir '.env')
foreach ($k in 'AIDEN_URL', 'AIDEN_TOKEN') { if (-not $dotenv[$k]) { throw "$k is missing from Plato\.env" } }

# Portainer login (same file and format as deploy-all.ps1)
$lines = @(Get-Content (Join-Path $root 'portainer.txt') | ForEach-Object { $_.Trim() } | Where-Object { $_ })
$cred = @{}
for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($lines[$i] -match '^(username|password)\s*[:=]\s*(.*)$') {
        $key = $Matches[1].ToLower(); $value = $Matches[2]
        if (-not $value -and $i + 1 -lt $lines.Count) { $value = $lines[++$i] }
        $cred[$key] = $value
    }
}
$jwt = (Invoke-RestMethod "$portainer/auth" -Method Post -ContentType 'application/json' -Body (@{ username = $cred.username; password = $cred.password } | ConvertTo-Json)).jwt
$headers = @{ Authorization = "Bearer $jwt" }

# ForEach-Object unrolls the JSON array (Invoke-RestMethod hands it over as one object)
$stack = Invoke-RestMethod "$portainer/stacks" -Headers $headers | ForEach-Object { $_ } | Where-Object { $_.Name -eq $stackName } | Select-Object -First 1
if (-not $stack) { throw "Portainer has no stack named '$stackName'. Run .\deploy\deploy.ps1 first." }

$envList = @(@($stack.Env) | Where-Object { $_ -and $_.name -notin 'AIDEN_URL', 'AIDEN_TOKEN' } | ForEach-Object { @{ name = $_.name; value = $_.value } })
$envList += @{ name = 'AIDEN_URL'; value = $dotenv['AIDEN_URL'] }
$envList += @{ name = 'AIDEN_TOKEN'; value = $dotenv['AIDEN_TOKEN'] }
$body = @{ stackFileContent = (Get-Content (Join-Path $PSScriptRoot 'portainer-stack.yml') -Raw); env = $envList; prune = $false; pullImage = $false }
Invoke-RestMethod "$portainer/stacks/$($stack.Id)?endpointId=$($stack.EndpointId)" -Method Put -Headers $headers -ContentType 'application/json' -Body ($body | ConvertTo-Json -Depth 6) -TimeoutSec 600 | Out-Null
Write-Host "Stack '$stackName' updated: $($envList.Count) environment variable(s), Aiden settings included."
