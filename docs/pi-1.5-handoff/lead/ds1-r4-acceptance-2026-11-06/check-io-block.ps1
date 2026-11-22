param([Parameter(Mandatory)][string]$Root)
$ErrorActionPreference='Stop'
$original='F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4/entry/Run-IsolatedHostCase.ps1'
function Invoke-BoundedOwnedCleanup {param([string]$reason) $script:cleanupCalls++}
function Emit-And-Exit {param([int]$code,[string]$reason) $script:observedCode=$code;throw 'CONTROLLED_EXIT'}
$rows=@()
foreach($case in @(@{name='original';path=$original},@{name='corrected';path=(Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1')})){
  $text=Get-Content -LiteralPath $case.path -Raw
  $start=$text.IndexOf('$runInfoPath = Join-Path')
  $end=$text.IndexOf('# AssignProcessToJobObject:', $start)
  if($start -lt 0 -or $end -lt $start){throw 'IO block changed'}
  $runDir=Join-Path $Root ('checks/io-block-'+$case.name)
  New-Item -ItemType Directory -Force -Path $runDir|Out-Null
  $Phase='io';$runTag='controlled';$nonce='controlled';$rootPid=123;$rootCreation=Get-Date;$outLog='not-used';$launcher='not-used'
  New-Item -ItemType Directory -Force -Path (Join-Path $runDir 'io-controlled.run-info.json')|Out-Null
  $summary=@{startedAt='controlled';cleanupVerified=$null;unexpectedError=$null}
  $proc=[pscustomobject]@{HasExited=$true};$script:cleanupCalls=0;$script:observedCode=$null;$caught=$null
  try{& ([scriptblock]::Create($text.Substring($start,$end-$start)))}catch{$caught=$_.Exception.Message}
  $rows+=@{case=$case.name;cleanupCalls=$script:cleanupCalls;exitCode=$script:observedCode;caught=$caught;scope='Exact source block with real file/directory collision; cleanup/exit functions are controlled observations, no live Job/process'}
}
if($rows[0].cleanupCalls -ne 0 -or $null -ne $rows[0].exitCode -or $rows[1].cleanupCalls -ne 1 -or $rows[1].exitCode -ne 8){throw 'Original/corrected IO gate differs from expected'}
$rows|ConvertTo-Json -Depth 8|Set-Content -LiteralPath (Join-Path $Root 'checks/IO-BLOCK-RED-GREEN.json')
$rows|ConvertTo-Json -Compress
