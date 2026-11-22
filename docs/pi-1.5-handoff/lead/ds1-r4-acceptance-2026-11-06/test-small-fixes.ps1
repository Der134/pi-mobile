param([Parameter(Mandatory)][string]$Root)
$ErrorActionPreference='Stop'
$results=@()
foreach ($file in @(Get-ChildItem -LiteralPath (Join-Path $Root 'scripts') -Filter '*.ps1') + @(Get-ChildItem -LiteralPath (Join-Path $Root 'entry') -Filter '*.ps1')) {
  $tokens=$null;$errors=$null
  [Management.Automation.Language.Parser]::ParseFile($file.FullName,[ref]$tokens,[ref]$errors)|Out-Null
  if ($errors.Count) {throw ('Parse failure '+$file.Name)}
}
. (Join-Path $Root 'scripts/Get-DS1ResidualCandidates.ps1')
$fakeRows=@(
  [pscustomobject]@{ProcessId=101;ParentProcessId=100;CommandLine=('pwsh -File '+$Root+'\scripts\driver.ps1 -Root '+$Root)},
  [pscustomobject]@{ProcessId=100;ParentProcessId=99;CommandLine=('cmd /c '+$Root+'\entry\Run.ps1')},
  [pscustomobject]@{ProcessId=99;ParentProcessId=0;CommandLine='parent'},
  [pscustomobject]@{ProcessId=201;ParentProcessId=0;CommandLine=('pwsh -File '+$Root+'\probes\leaf.ps1')},
  [pscustomobject]@{ProcessId=202;ParentProcessId=0;CommandLine=('unrelated --mention '+$Root)},
  [pscustomobject]@{ProcessId=203;ParentProcessId=0;CommandLine=('pwsh -File '+$Root+'-other\probes\leaf.ps1')}
)
$hits=@(Get-DS1ResidualCandidates -Rows $fakeRows -Root $Root.Replace('\','/') -ObserverPid 101)
if ($hits.Count -ne 1 -or $hits[0].ProcessId -ne 201) {throw 'Residual candidate boundary failed'}
$results+=@{case='controlled process snapshot';ok=$true;candidate=201;excluded=@(101,100,99,202,203);scope='No CIM or kill; checks exact selector'}
try {Get-DS1ResidualCandidates -Rows @() -Root $Root -ObserverPid 101;throw 'Expected missing observer refusal'} catch {if ($_.Exception.Message -ne 'Observer missing from current process snapshot') {throw}}
$results+=@{case='empty process observation';ok=$true}
# Real observer/ancestor chain plus two self-created live samples. Terminate only held Process objects.
$leafPath=Join-Path $Root 'probes/selector-leak.ps1';Set-Content -LiteralPath $leafPath -Value 'Start-Sleep -Seconds 60'
$mentionPath=Join-Path $Root 'mention.ps1';Set-Content -LiteralPath $mentionPath -Value 'param([string]$Mention); Start-Sleep -Seconds 60'
$leaf=$null;$sentinel=$null
try {
  $leaf=Start-Process pwsh -ArgumentList '-NoProfile','-File',$leafPath -NoNewWindow -PassThru
  $sentinel=Start-Process pwsh -ArgumentList '-NoProfile','-File',$mentionPath,'-Mention',$Root -NoNewWindow -PassThru
  Start-Sleep -Milliseconds 800
  $hits=@(Get-DS1ResidualCandidates -Rows @(Get-CimInstance Win32_Process -ErrorAction Stop) -Root $Root -ObserverPid $PID)
  if ($hits.ProcessId -notcontains $leaf.Id -or $hits.ProcessId -contains $sentinel.Id -or $hits.ProcessId -contains $PID) {throw 'Live selector boundary failed'}
  if ($leaf.HasExited -or $sentinel.HasExited) {throw 'Observation killed or lost sample'}
  $results+=@{case='live leak positive and unrelated path sentinel';ok=$true;leakPid=$leaf.Id;sentinelPid=$sentinel.Id;bothAliveAfterObservation=$true;scanKills=0}
} finally {
  foreach($process in @($leaf,$sentinel)) {if($null -ne $process -and -not $process.HasExited){$process.Kill();$process.WaitForExit()}}
}
$results|ConvertTo-Json -Depth 8|Set-Content -LiteralPath (Join-Path $Root 'checks/SMALL-FIX-TESTS.json')
Write-Output 'Parser and controlled/live residual selection checks passed; no scan-driven kill.'
