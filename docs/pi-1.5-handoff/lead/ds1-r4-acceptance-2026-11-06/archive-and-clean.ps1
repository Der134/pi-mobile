$ErrorActionPreference='Stop'
$work=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'WORKSPACE.json') -Raw|ConvertFrom-Json
$target=(Resolve-Path -LiteralPath $work.root).Path
$workspace=[IO.Path]::GetFullPath($env:PI_ANDROID_WORKSPACE_ROOT).TrimEnd('\')+'\'
if(-not $target.StartsWith($workspace,[StringComparison]::OrdinalIgnoreCase) -or $target -eq $workspace.TrimEnd('\')){throw 'Cleanup outside own workspace'}
if((Get-Content -LiteralPath (Join-Path $target 'owner.txt') -Raw) -cne $PSScriptRoot){throw 'Owner mismatch'}
if(@(Get-ChildItem -LiteralPath $target -Recurse -Force|Where-Object{ $_.Attributes -band [IO.FileAttributes]::ReparsePoint }).Count){throw 'Reparse point: no recursive cleanup'}
. (Join-Path $target 'scripts/Get-DS1ResidualCandidates.ps1')
$left=@(Get-DS1ResidualCandidates -Rows @(Get-CimInstance Win32_Process -ErrorAction Stop) -Root $target -ObserverPid $PID)
if($left.Count){throw 'Live candidate remains; do not delete work tree'}
Copy-Item -LiteralPath (Join-Path $target 'checks/IO-BLOCK-RED-GREEN.json') -Destination (Join-Path $PSScriptRoot 'checks/IO-BLOCK-RED-GREEN.json')
$verified=@()
foreach($file in @(Get-ChildItem -LiteralPath (Join-Path $target 'checks') -File -Recurse)){
  $relative=$file.FullName.Substring($target.Length+1)
  $durable=Join-Path $PSScriptRoot $relative
  if(-not(Test-Path -LiteralPath $durable)){
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $durable)|Out-Null
    Copy-Item -LiteralPath $file.FullName -Destination $durable
  }
  $digest=(Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash
  if((Get-FileHash -LiteralPath $durable -Algorithm SHA256).Hash -ne $digest){throw ('Durable evidence mismatch '+$relative)}
  $verified+=@{path=$relative;sha256=$digest.ToLowerInvariant()}
}
Copy-Item -LiteralPath (Join-Path $target 'scripts/run-gates-real-partB-only.ps1') -Destination (Join-Path $PSScriptRoot 'adapted-partB.ps1')
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'ARCHIVE-CHECKS.json'),($verified|ConvertTo-Json -Depth 6)+"`n",[Text.UTF8Encoding]::new($false))
$ownFiles=@(Get-ChildItem -LiteralPath $target -File -Recurse -Force)
$logical=($ownFiles|Measure-Object Length -Sum).Sum
$before=(Get-PSDrive D).Free
Remove-Item -LiteralPath $target -Recurse -Force -ErrorAction Stop
$after=(Get-PSDrive D).Free
if(Test-Path -LiteralPath $target){throw 'Own directory retained'}
$rec=@{target=$target;ownerMatched=$true;reparsePoints=0;liveCandidatesBefore=0;filesBefore=$ownFiles.Count;logicalBytes=$logical;freeBefore=$before;freeAfter=$after;observedFreeDelta=($after-$before);spaceAttribution='UNKNOWN: concurrent volume activity; not attributed to this task';existsAfter=$false;method='native Remove-Item exact LiteralPath';otherWorkerTreesTouched=$false}
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'CLEANUP.json'),($rec|ConvertTo-Json -Depth 8)+"`n",[Text.UTF8Encoding]::new($false))
$rec|ConvertTo-Json -Compress
