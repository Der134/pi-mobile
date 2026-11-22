$ErrorActionPreference = 'Stop'
$candidate = Join-Path $PSScriptRoot 'Run-IsolatedHostCase-exit-fix.ps1'
$tokens = $null
$errors = $null
[System.Management.Automation.Language.Parser]::ParseFile($candidate, [ref]$tokens, [ref]$errors) | Out-Null
if ($errors.Count -ne 0) { throw ($errors | Out-String) }
$raw = & pwsh -NoProfile -File $candidate -AppDir 'F:\workspace\pi-mobile' -TestFile 'not-executed.dart' 2>&1 | Out-String
$code = $LASTEXITCODE
if ($code -ne 1 -or $raw -notmatch 'exact nonempty case name is required') { throw 'Empty case selection was not refused as expected' }
$record = [ordered]@{ parserErrors = 0; emptySelectorExitCode = $code; stderr = $raw; scope = 'Parser and pre-launch refusal only; no Flutter case, asset install, or device executed' }
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'DS1-EXIT-FIX-CHECK.json'), ($record | ConvertTo-Json -Depth 4), [Text.UTF8Encoding]::new($false))
$record | ConvertTo-Json -Depth 4 -Compress
