param([Parameter(Mandatory=$true)][string]$Root, [Parameter(Mandatory=$true)][string]$Node, [ValidateSet('complete','stop','foreground')][string]$Mode='complete')
$ErrorActionPreference='Stop'
if (Test-Path $Root) { throw 'Use a new isolated root' }
New-Item -ItemType Directory -Force $Root,"$Root/agent","$Root/home","$Root/cwd","$Root/tmp","$Root/logs","$Root/engine" | Out-Null
$handoff=$PSScriptRoot
$pi=Join-Path $handoff '../W3/candidate/app/assets/engine/pi.tgz'
tar -xzf (Join-Path $handoff 'fixed-npm.tgz') -C "$Root/agent"
if ($LASTEXITCODE -ne 0) { throw 'npm extract failed' }
tar -xzf $pi -C "$Root/engine"
if ($LASTEXITCODE -ne 0) { throw 'engine extract failed' }
Copy-Item (Join-Path $handoff 'config/agent/*') "$Root/agent" -Recurse -Force
Copy-Item (Join-Path $handoff '*.mjs') $Root
$env:W4_ROOT=$Root; $env:W4_NODE=$Node; $env:W4_CLI="$Root/engine/pi-apk/dist/cli.js"
$env:TMPDIR="$Root/tmp"; $env:TMP=$env:TMPDIR; $env:TEMP=$env:TMPDIR; $env:PI_SUBAGENTS_TEMP_ROOT="$Root/tmp/pi-subagents-probe"
if ($Mode -eq 'foreground') { & $Node "$Root/foreground.mjs" } else { & $Node "$Root/subagent.mjs" $Mode }
exit $LASTEXITCODE
