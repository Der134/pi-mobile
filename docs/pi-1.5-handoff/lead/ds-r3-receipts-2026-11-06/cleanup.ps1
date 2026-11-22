$ErrorActionPreference='Stop'
$record=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'WORKSPACE.json') -Encoding utf8 -Raw|ConvertFrom-Json
$expected='D:\PiAndroidTemp\workspaces\lead-r3-syntax-3jamfred'
$resolved=(Resolve-Path -LiteralPath $record.root).Path
if ($resolved -cne $expected) {throw 'Unexpected cleanup target'}
$item=Get-Item -LiteralPath $resolved -Force
if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {throw 'Task root is a reparse point'}
$owner=Get-Content -LiteralPath (Join-Path $resolved 'owner.json') -Encoding utf8 -Raw|ConvertFrom-Json
if ($owner.owner -ne 'leader r3 receipt syntax checks' -or $owner.root -cne $resolved) {throw 'Owner mismatch'}
$files=@(Get-ChildItem -LiteralPath $resolved -Recurse -File -Force)
$beforeBytes=($files|Measure-Object Length -Sum).Sum
$beforeFree=(Get-PSDrive D).Free
Remove-Item -LiteralPath $resolved -Recurse -Force -ErrorAction Stop
$absent=-not (Test-Path -LiteralPath $resolved)
if (-not $absent) {throw 'Owned task root remains'}
$afterFree=(Get-PSDrive D).Free
$result=@{target=$resolved;ownerVerified=$true;fileCount=$files.Count;logicalBytes=$beforeBytes;absentAfter=$absent;observedVolumeFreeDelta=$afterFree-$beforeFree;volumeDeltaAttribution='UNKNOWN: concurrent filesystem activity not controlled'}
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'CLEANUP.json'),($result|ConvertTo-Json),[Text.UTF8Encoding]::new($false))
$result|ConvertTo-Json -Compress
