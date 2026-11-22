param([Parameter(Mandatory=$true)][ValidateSet('foreground','complete','stop')][string]$Mode)
$ErrorActionPreference='Stop'
$out=$PSScriptRoot
$handoff=Split-Path $out -Parent
$tempRoot=(Get-Content -LiteralPath (Join-Path $out 'temp-path.txt') -Raw).Trim()
$root=Join-Path $tempRoot ("faux-"+$Mode)
if (Test-Path -LiteralPath $root) { throw "case root already exists: $root" }
foreach($d in @($root,"$root/agent","$root/home","$root/cwd","$root/tmp","$root/logs","$root/engine")) { New-Item -ItemType Directory -Path $d | Out-Null }
& tar.exe -xzf (Join-Path $handoff 'C3/fixed-npm.tgz') -C "$root/agent"
if($LASTEXITCODE -ne 0){throw 'fixed npm extraction failed'}
& tar.exe -xzf (Join-Path $handoff 'W3/candidate/app/assets/engine/pi.tgz') -C "$root/engine"
if($LASTEXITCODE -ne 0){throw 'engine extraction failed'}
Copy-Item (Join-Path $handoff 'C3/config/agent/settings.json') "$root/agent/settings.json"
New-Item -ItemType Directory -Force "$root/agent/extensions","$root/agent/agents" | Out-Null
Copy-Item (Join-Path $out 'probe-faux.ts') "$root/agent/extensions/probe-faux.ts"
@'
---
name: probe
description: Local zero-cost compatibility probe
model: w4faux/w4-model
tools: read
---
Reply exactly W4-CHILD-OK.
'@ | Set-Content -Encoding UTF8 "$root/agent/agents/probe.md"
Copy-Item (Join-Path $handoff 'C3/w4-rpc.mjs') "$root/w4-rpc.mjs"
Copy-Item (Join-Path $out 'faux-case.mjs') "$root/faux-case.mjs"
$env:W4_ROOT=$root
$env:W4_NODE='D:\Programs\nodejs\node.exe'
$env:W4_CLI="$root/engine/pi-apk/dist/cli.js"
$env:TMP="$root/tmp"; $env:TEMP="$root/tmp"; $env:TMPDIR="$root/tmp"
& $env:W4_NODE "$root/faux-case.mjs" $Mode
$code=$LASTEXITCODE
Copy-Item "$root/logs" (Join-Path $out ("faux-"+$Mode)) -Recurse
exit $code
