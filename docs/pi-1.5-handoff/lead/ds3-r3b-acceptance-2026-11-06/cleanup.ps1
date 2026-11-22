$ErrorActionPreference='Stop'
$w=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'WORKSPACE.json') -Raw|ConvertFrom-Json
$target=(Resolve-Path -LiteralPath $w.root).Path
$allowed=[IO.Path]::GetFullPath($env:PI_ANDROID_WORKSPACE_ROOT).TrimEnd('\')+'\'
if(-not $target.StartsWith($allowed,[StringComparison]::OrdinalIgnoreCase) -or $target -eq $allowed.TrimEnd('\')){throw 'Cleanup path invalid'}
if((Get-Content -LiteralPath (Join-Path $target 'owner.txt') -Raw) -cne $PSScriptRoot){throw 'Owner mismatch'}
if(@(Get-ChildItem -LiteralPath $target -Recurse -Force|Where-Object{ $_.Attributes -band [IO.FileAttributes]::ReparsePoint }).Count){throw 'Reparse point found'}
$rows=@(Get-CimInstance Win32_Process -ErrorAction Stop)
$protected=@{};$cursor=$PID
while($cursor -gt 0 -and -not $protected.ContainsKey($cursor)){
  $protected[$cursor]=$true;$row=@($rows|Where-Object{[int]$_.ProcessId -eq $cursor})
  if($row.Count -ne 1){break};$cursor=[int]$row[0].ParentProcessId
}
$prefix=$target.Replace('\','/').ToLowerInvariant()
$live=@($rows|Where-Object{$_.CommandLine -and -not $protected.ContainsKey([int]$_.ProcessId) -and ([string]$_.CommandLine).Replace('\','/').ToLowerInvariant().Contains($prefix)})
if($live.Count){throw 'Possible live task process; cleanup stopped, no kill attempted'}
$files=@(Get-ChildItem -LiteralPath $target -File -Recurse -Force)
$logical=($files|Measure-Object Length -Sum).Sum;$before=(Get-PSDrive D).Free
Remove-Item -LiteralPath $target -Recurse -Force -ErrorAction Stop
$after=(Get-PSDrive D).Free
if(Test-Path -LiteralPath $target){throw 'Task root remains'}
$record=@{target=$target;ownerMatched=$true;reparsePoints=0;liveTaskCandidates=0;files=$files.Count;logicalBytes=$logical;freeBefore=$before;freeAfter=$after;observedVolumeDelta=($after-$before);spaceAttribution='UNKNOWN: concurrent volume activity, delta not attributed';existsAfter=$false;method='Native exact LiteralPath';otherWorkerRootsTouched=$false}
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'CLEANUP.json'),($record|ConvertTo-Json -Depth 8)+"`n",[Text.UTF8Encoding]::new($false))
$record|ConvertTo-Json -Compress
