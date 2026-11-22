$ErrorActionPreference='Stop'
$original='F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16-R3\entry\Run-IsolatedHostCase.ps1'
$candidate='D:\PiAndroidTemp\workspaces\DS1-20261106R4-a7f3\entry\Run-IsolatedHostCase-R4.ps1'
$tokens=$null; $errors=$null
[Management.Automation.Language.Parser]::ParseFile($candidate,[ref]$tokens,[ref]$errors)|Out-Null
if ($errors.Count) { throw 'Candidate parse failed' }
function Emit-And-Exit([int]$code,[string]$reason) { $script:observed=@{code=$code;reason=$reason}; throw 'CONTROLLED_GATE_STOP' }
function Check-Gate([string]$path,[string]$caseName) {
  $text=Get-Content -LiteralPath $path -Encoding utf8 -Raw
  $mark='# ---------------- exit gates ----------------'
  if (-not $text.Contains($mark)) { throw 'Missing gate marker' }
  $gate=[scriptblock]::Create($text.Substring($text.IndexOf($mark)))
  $summary=@{observationFailed=$false;cleanupVerified=$true;exit=0;gates=@{controlScope='job-object'};job=@{assigned=$true;killOnClose=$true;terminated=$true;activeAfterTerminate=0;activeAfterRun=0;leftoverTerminated=$true;activeAfterLeftoverCleanup=0}}
  $timedOut=$false; $unproven=@(); $business=@(@{name='case';doneMs=10;result='success'});$NamePattern='case';$machineDone=@{success=$true};$HardTimeoutSec=3
  switch ($caseName) {
    'timeout-failed' {$timedOut=$true;$summary.job.terminated=$false;$summary.job.activeAfterTerminate=1;$summary.cleanupVerified=$false}
    'leftover-failed' {$summary.job.activeAfterRun=1;$summary.job.leftoverTerminated=$false;$summary.job.activeAfterLeftoverCleanup=1}
    'query-null' {$summary.job.activeAfterRun=$null}
    'kill-on-close-false' {$summary.job.killOnClose=$false}
    'timeout-clean' {$timedOut=$true}
    'normal-clean' {}
    default {throw 'Unknown controlled case'}
  }
  $script:observed=$null
  try {& $gate} catch {if ($_.Exception.Message -ne 'CONTROLLED_GATE_STOP') {throw}}
  return $script:observed
}
$expect=@{'timeout-failed'=@(124,7);'leftover-failed'=@(0,7);'query-null'=@(0,8);'kill-on-close-false'=@(0,9);'timeout-clean'=@(124,124);'normal-clean'=@(0,0)}
$rows=@()
foreach ($name in $expect.Keys) {
  $before=Check-Gate $original $name; $after=Check-Gate $candidate $name
  if ($before.code -ne $expect[$name][0] -or $after.code -ne $expect[$name][1]) {throw ('Wrong exit result: '+$name)}
  $rows+=@{case=$name;original=$before;corrected=$after}
}
$result=@{parserErrors=0;cases=$rows;scope='Exact original/candidate exit blocks with controlled job state. No Job API, CIM, child process or kill executed.'}
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'JOB-GATES-CHECK.json'),($result|ConvertTo-Json -Depth 7),[Text.UTF8Encoding]::new($false))
$result|ConvertTo-Json -Depth 7 -Compress
