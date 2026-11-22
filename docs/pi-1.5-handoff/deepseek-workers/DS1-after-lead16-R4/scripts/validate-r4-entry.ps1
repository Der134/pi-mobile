# DS1-R4: static validation of the final entry bytes (parser + leader gate matrix on the R4 entry).
param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
$ErrorActionPreference = 'Stop'
$entry = Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1'
$dispatch = 'D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2'
$ev = Join-Path $Root 'checks/entry'
New-Item -ItemType Directory -Force -Path $ev, (Join-Path $ev 'leader-gates') | Out-Null
$out = [ordered]@{ entry = $entry; bytes = (Get-Item -LiteralPath $entry).Length; sha256 = (Get-FileHash -LiteralPath $entry -Algorithm SHA256).Hash.ToLower() }
function Read-Squash([string]$path) {
  if (-not (Test-Path -LiteralPath $path)) { return '' }
  $raw = Get-Content -LiteralPath $path -Raw -ErrorAction SilentlyContinue
  if ($null -eq $raw) { return '' }
  return (($raw -replace '\s+', ' ').Trim())
}
$tokens = $null; $errs = $null
[Management.Automation.Language.Parser]::ParseFile($entry, [ref]$tokens, [ref]$errs) | Out-Null
$out.parserErrors = @($errs).Count
$out.parserErrorMessages = @($errs | ForEach-Object { $_.Message + ' @ ' + $_.Extent.StartLineNumber })
$text = Get-Content -LiteralPath $entry -Raw
$markers = [ordered]::new()
foreach ($m in @('# ---------------- preflight (nothing is launched) ----------------', '# ---------------- job object: pre-launch hard gates', '# ---------------- launcher with handshake', '# ---------------- launch, root identity, assignment', '# ---------------- poll ----------------', '# ---------------- terminate only what we own', '# ---------------- cleanup verification', '# ---------------- machine events ----------------', '# ---------------- exit gates ----------------')) {
  $markers[$m] = ([regex]::Matches($text, [regex]::Escape($m))).Count
}
$out.markers = $markers
$out.hasGotoRunFallback = $text.Contains('if %n% GEQ 600 goto run')
$out.hasGiveupWithoutBusiness = $text.Contains(':giveup')
$out.uniqueNonceInPaths = ($text.Contains("$runTag + '.ready'") -and $text.Contains("$runTag + '.go'") -and $text.Contains("$runTag + '.launcher.cmd'"))
# leader gate matrix on the R4 bytes: only the candidate path differs from the leader's script.
$leaderCheck = Get-Content -LiteralPath (Join-Path $dispatch 'check-job-gates.ps1') -Raw
$candidateLine = '$candidate=Join-Path $PSScriptRoot ''Run-IsolatedHostCase-job-gate-fix.ps1'''
if (-not $leaderCheck.Contains($candidateLine)) { throw 'leader check candidate anchor missing' }
$adapted = $leaderCheck.Replace($candidateLine, ('$candidate=''' + $entry + ''''))
$adaptedPath = Join-Path $ev 'leader-gates/check-job-gates-r4.ps1'
[IO.File]::WriteAllText($adaptedPath, $adapted, [Text.UTF8Encoding]::new($false))
$o = Join-Path $ev 'job-gates-r4.stdout.txt'; $e = Join-Path $ev 'job-gates-r4.stderr.txt'
$p = Start-Process -FilePath 'pwsh.exe' -ArgumentList '-NoProfile', '-File', $adaptedPath -NoNewWindow -Wait -PassThru -RedirectStandardOutput $o -RedirectStandardError $e
$out.leaderGateCheckExit = $p.ExitCode
$out.leaderGateStdout = Read-Squash $o
$out.leaderGateStderr = Read-Squash $e
$jsonPath = Join-Path (Split-Path -Parent $adaptedPath) 'JOB-GATES-CHECK.json'
if (Test-Path -LiteralPath $jsonPath) {
  Copy-Item -LiteralPath $jsonPath -Destination (Join-Path $ev 'JOB-GATES-CHECK-R4.json') -Force
  $m = Get-Content -LiteralPath $jsonPath -Raw | ConvertFrom-Json
  $rows = @(); foreach ($c in $m.cases) { $rows += [ordered]@{ case = $c.case; original = $c.original.code; r4 = $c.corrected.code; r4reason = $c.corrected.reason } }
  $out.matrix = $rows
}
$out.ok = ($out.parserErrors -eq 0) -and ($out.leaderGateCheckExit -eq 0) -and (-not $out.hasGotoRunFallback) -and $out.uniqueNonceInPaths -and ($out.markers['# ---------------- exit gates ----------------'] -eq 1)
[ordered]@{ ok = $out.ok; detail = $out } | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $ev 'ENTRY-STATIC-R4.json') -Encoding utf8
Write-Output ('ENTRY-STATIC ok=' + $out.ok + ' parserErrors=' + $out.parserErrors + ' leaderGateExit=' + $out.leaderGateCheckExit + ' sha=' + $out.sha256)
if (-not $out.ok) { exit 1 }
