$ErrorActionPreference = 'Stop'
$taskOutput = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\schema-nine-fix'
$taskTempPaths = @(
  'C:\Users\12648\AppData\Local\Temp\pipocket-schema-nine-fix-3krrxj6c',
  'C:\Users\12648\AppData\Local\Temp\pipocket-c3v2-independent-wdnaj01h'
)
$taskTempBase = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\') + '\'
$taskChecks = @()
foreach ($taskTempPath in $taskTempPaths) {
  $taskFullPath = [IO.Path]::GetFullPath($taskTempPath)
  if (-not $taskFullPath.StartsWith($taskTempBase, [StringComparison]::OrdinalIgnoreCase)) { throw 'Temporary target outside expected root' }
  $taskItem = Get-Item -LiteralPath $taskFullPath -Force
  if ($taskItem.FullName -ne $taskFullPath -or ($taskItem.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Unexpected temporary root' }
  $taskChecks += @{ path = $taskFullPath; verifiedWithinSystemTemp = $true; reparsePoint = $false }
}
$taskChecks | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath "$taskOutput\cleanup-targets.json" -Encoding utf8
$taskResults = @()
foreach ($taskCheck in $taskChecks) {
  try {
    Remove-Item -LiteralPath $taskCheck.path -Recurse -Force
    $taskAbsent = -not (Test-Path -LiteralPath $taskCheck.path)
    $taskResults += @{ path = $taskCheck.path; removed = $taskAbsent; rereadAbsent = $taskAbsent; error = $null }
  } catch {
    $taskResults += @{ path = $taskCheck.path; removed = $false; rereadAbsent = $false; error = $_.Exception.Message }
  }
}
@{ classification = 'FACT'; targets = $taskResults; previouslyDeniedRootsTouched = $false } | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath "$taskOutput\CLEANUP.json" -Encoding utf8
$taskResults | ConvertTo-Json -Depth 5
if ($taskResults | Where-Object { -not $_.rereadAbsent }) { exit 1 }
