# DS1-R4: fast runtime smoke of the rebuilt entry bytes (stub runner only, no flutter).
param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')
$ErrorActionPreference = 'Stop'
$entry = Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1'
$probes = Join-Path $Root 'probes'
$res = Join-Path $Root 'checks/smoke'
New-Item -ItemType Directory -Force -Path $res | Out-Null
$stub = Join-Path $probes 'stub-events.cmd'
$results = @()
function Smoke([string]$id, [string]$phase, [hashtable]$envMap, [int]$hard) {
  $cmd = Join-Path $Root ('ops/smoke-' + $id + '.cmd')
  $lines = @('@echo off', ('set "DS1_ISO_ROOT=' + (Join-Path $Root 'iso') + '"'))
  foreach ($k in $envMap.Keys) { $lines += ('set "' + $k + '=' + $envMap[$k] + '"') }
  $lines += ('pwsh.exe -NoProfile -File "{0}" -AppDir "{1}" -TestFile "test/host/leader_settings_closeout_test.dart" -NamePattern "r4 controlled case" -Phase {2} -HardTimeoutSec {3} -CleanupGraceSec 5 -ResultDir "{4}" -RunnerPath "{5}"' -f $entry, (Join-Path $Root 'repo/app'), $phase, $hard, $res, $stub)
  $lines += 'exit /b %errorlevel%'
  Set-Content -LiteralPath $cmd -Value $lines -Encoding ascii
  $sf = Join-Path $res ($id + '.summary.json'); $ef = Join-Path $res ($id + '.stderr.txt')
  $p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d', '/c', $cmd -NoNewWindow -Wait -PassThru -RedirectStandardOutput $sf -RedirectStandardError $ef
  $s = $null
  $raw = Get-Content -LiteralPath $sf -Raw -ErrorAction SilentlyContinue
  if ($raw) { try { $s = $raw | ConvertFrom-Json } catch { } }
  $errRaw = Get-Content -LiteralPath $ef -Raw -ErrorAction SilentlyContinue
  if ($null -eq $errRaw) { $errRaw = '' }
  return [ordered]@{ id = $id; exit = $p.ExitCode; reason = $(if ($s) { $s.reason } else { 'NO_SUMMARY' }); summaryPath = $sf; stderrTail = (($errRaw -replace '\s+', ' ').Trim()); job = $(if ($s) { $s.job } else { $null }); cleanupVerified = $(if ($s) { $s.cleanupVerified } else { $null }); machineLog = $(if ($s) { $s.machineLog } else { $null }); machineLogBytes = $(if ($s -and $s.machineLog -and (Test-Path -LiteralPath $s.machineLog)) { (Get-Item -LiteralPath $s.machineLog).Length } else { 0 }); runDir = $(if ($s) { $s.runDir } else { $null }) }
}
$results += Smoke 'smoke-success' 'smokeok' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_LEAK = '0' } 60
$results += Smoke 'smoke-timeout' 'smoketo' @{ STUB_CASE = 'r4 controlled case'; STUB_EXIT = '0'; STUB_SLEEP = '20' } 3
$fail = @()
if ($results[0].exit -ne 0) { $fail += 'smoke-success exit=' + $results[0].exit }
if ($results[0].machineLogBytes -le 0) { $fail += 'smoke-success no machine log' }
if ($results[1].exit -ne 124) { $fail += 'smoke-timeout exit=' + $results[1].exit }
$out = [ordered]@{ entry = $entry; entrySha256 = (Get-FileHash -LiteralPath $entry -Algorithm SHA256).Hash.ToLower(); cases = $results; failures = $fail; ok = ($fail.Count -eq 0) }
$out | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $res 'SMOKE-R4.json') -Encoding utf8
Write-Output ('SMOKE ok=' + $out.ok + ' successExit=' + $results[0].exit + ' timeoutExit=' + $results[1].exit + ' successReason=' + $results[0].reason)
foreach ($f in $fail) { Write-Output ('  FAIL ' + $f) }
foreach ($r in $results) { if ($r.stderrTail -ne '') { Write-Output ('  STDERR ' + $r.id + ': ' + $r.stderrTail) } }
if ($fail.Count -gt 0) { exit 1 }
