$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSVersion.Major -lt 7) { throw 'Run this script with PowerShell 7' }
$taskOut = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\C3-R4-latest-review'
$taskPlan = Get-Content -LiteralPath "$taskOut\CLEANUP-TARGETS.json" -Raw | ConvertFrom-Json
if ($taskPlan.newRootCount -ne 8 -or -not $taskPlan.disjointFromOldDeniedRoots) { throw 'Unexpected cleanup plan' }
$taskTemp = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\')
$taskVerified = @()
foreach ($taskPath in $taskPlan.newRoots) {
  $taskFull = [IO.Path]::GetFullPath($taskPath)
  if ([IO.Path]::GetDirectoryName($taskFull) -ne $taskTemp -or [IO.Path]::GetFileName($taskFull) -notlike 'pipocket-c3-*') { throw 'Temporary target outside expected scope' }
  if (Test-Path -LiteralPath $taskFull) {
    $taskItem = Get-Item -LiteralPath $taskFull -Force
    if ($taskItem.FullName -ne $taskFull -or ($taskItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Unexpected temporary root' }
  }
  $taskVerified += $taskFull
}
$taskRows = @()
foreach ($taskFull in $taskVerified) {
  try {
    if (Test-Path -LiteralPath $taskFull) { Remove-Item -LiteralPath $taskFull -Recurse -Force }
    $taskAbsent = -not (Test-Path -LiteralPath $taskFull)
    $taskRows += @{ path=$taskFull; rereadAbsent=$taskAbsent; error=$null }
  } catch {
    $taskRows += @{ path=$taskFull; rereadAbsent=$false; error=$_.Exception.Message }
  }
}
@{ classification='FACT'; roots=$taskRows; oldDeniedRootsWrittenOrCleaned=$false; oldMirrorsReadOnlyHashed=$true } | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath "$taskOut\CLEANUP.json" -Encoding utf8
$taskRows | ConvertTo-Json -Depth 5
if ($taskRows | Where-Object { -not $_.rereadAbsent }) { exit 1 }
