param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R3-20261106-113548')
$ErrorActionPreference = 'Stop'
$entry = Join-Path $Root 'entry\Run-IsolatedHostCase-R3.ps1'
$appDir = Join-Path $Root 'repo\app'
$resDir = Join-Path $Root 'checks\real-runs'
New-Item -ItemType Directory -Force -Path $resDir | Out-Null
$runner = 'F:\flutter-sdk\bin\flutter.bat'
$out = @()
function Invoke-Real([string]$id, [string]$name, [int]$hardSec, [string]$phase) {
  $summaryFile = Join-Path $resDir ($id + '.summary.json')
  $errFile = Join-Path $resDir ($id + '.entry-stderr.txt')
  $cmd = Join-Path $Root ('ops\real-' + $id + '.cmd')
  $l1 = '@echo off'
  $l2 = 'set "DS1_CLOSEOUT_ROOT={0}"' -f $Root
  $l3 = 'set "DS1_CLOSEOUT_NODE=D:/Programs/nodejs/node.exe"'
  $l4 = 'set "DS1_CLOSEOUT_PHASE={0}"' -f $phase
  $l5 = 'set "DS1_ISO_ROOT={0}"' -f (Join-Path $Root 'iso')
  $l6 = 'pwsh.exe -NoProfile -File "{0}" -AppDir "{1}" -TestFile "test/host/leader_settings_closeout_test.dart" -NamePattern "{2}" -Phase {3} -HardTimeoutSec {4} -CleanupGraceSec 15 -ResultDir "{5}" -RunnerPath "{6}"' -f $entry, $appDir, $name, $phase, $hardSec, $resDir, $runner
  $l7 = 'exit /b %errorlevel%'
  Set-Content -LiteralPath $cmd -Value @($l1,$l2,$l3,$l4,$l5,$l6,$l7) -Encoding ascii
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d','/c',$cmd -NoNewWindow -Wait -PassThru -RedirectStandardOutput $summaryFile -RedirectStandardError $errFile
  $sw.Stop()
  $s = $null; try { $s = Get-Content -LiteralPath $summaryFile -Raw | ConvertFrom-Json } catch { }
  $case = $null
  if ($s) { $case = @($s.cases | Where-Object { $_.name -notlike 'loading *' -and $_.name -ne '(tearDownAll)' }) | Select-Object -First 1 }
  $rec = [ordered]@{
    id=$id; exit=$p.ExitCode; wallSeconds=[Math]::Round($sw.Elapsed.TotalSeconds,3)
    caseName=$(if($case){$case.name}else{$null}); caseResult=$(if($case){$case.result}else{$null})
    caseDurationMs=$(if($case){($case.doneMs - $case.startMs)}else{$null})
    reason=$(if($s){$s.reason}else{'NO_SUMMARY'})
    cleanupVerified=$(if($s){$s.cleanupVerified}else{$null})
    controlScope=$(if($s){$s.gates.controlScope}else{$null})
    jobAssigned=$(if($s){$s.job.assigned}else{$null})
    ownedCount=$(if($s){@($s.ownedProcesses).Count}else{$null})
    stillAlive=$(if($s){@($s.stillAliveAfterCleanup).Count}else{$null})
    rootExit=$(if($s){$s.exit}else{$null})
    summaryPath=$summaryFile
  }
  return $rec
}
$normal = Invoke-Real 'r3-real-normal-first-save' 'first save prepares bundled runtime then takes the common lock' 300 'realnormal'
$out += $normal
Write-Host ('{0,-26} exit={1} wall={2}s case={3} dur={4}ms scope={5} cleanup={6}' -f $normal.id,$normal.exit,$normal.wallSeconds,$normal.caseResult,$normal.caseDurationMs,$normal.controlScope,$normal.cleanupVerified)
$victim = Invoke-Real 'r3-real-victim-after-normal' 'first save fails closed if bundled runtime cannot be prepared' 180 'realvictim'
$out += $victim
Write-Host ('{0,-26} exit={1} wall={2}s case={3} dur={4}ms scope={5} cleanup={6}' -f $victim.id,$victim.exit,$victim.wallSeconds,$victim.caseResult,$victim.caseDurationMs,$victim.controlScope,$victim.cleanupVerified)
[ordered]@{ runs = $out } | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $Root 'checks\REAL-CASE-RUNS-R3.json') -Encoding utf8
Write-Output 'WROTE checks/REAL-CASE-RUNS-R3.json'
