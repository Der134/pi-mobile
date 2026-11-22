$ErrorActionPreference = 'Stop'
$taskOut = $PSScriptRoot
$taskData = Get-Content -LiteralPath (Join-Path $taskOut 'OWNED-TEMPS.json') -Raw | ConvertFrom-Json
$taskSystemTemp = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd([IO.Path]::DirectorySeparatorChar)
$taskRows = @()
foreach ($taskRoot in $taskData.roots) {
  $taskAbsolute = [IO.Path]::GetFullPath($taskRoot).TrimEnd([IO.Path]::DirectorySeparatorChar)
  if (-not $taskAbsolute.StartsWith($taskSystemTemp + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) { throw 'Cleanup outside system TEMP' }
  $taskName = [IO.Path]::GetFileName($taskAbsolute)
  if ($taskName -notmatch '^(pipocket-ds-review-|pipocket-ds1-lead-review-|ds2-reset-audit-|pipocket-review-ds3-)[A-Za-z0-9_-]+$') { throw 'Unknown audit root identity' }
  $taskRefs = @(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and $_.CommandLine.Contains($taskAbsolute) })
  if ($taskRefs.Count -gt 0) {
    $taskRows += @{path=$taskAbsolute;status='RETAINED_PROCESS_REFERENCE';pids=@($taskRefs | ForEach-Object ProcessId)}
    continue
  }
  $taskExisted = Test-Path -LiteralPath $taskAbsolute
  if ($taskExisted) { Remove-Item -LiteralPath $taskAbsolute -Recurse -Force -ErrorAction Stop }
  $taskRemaining = Test-Path -LiteralPath $taskAbsolute
  if ($taskRemaining) { throw 'Audit directory remains after cleanup' }
  $taskRows += @{path=$taskAbsolute;existed=$taskExisted;remaining=$taskRemaining;status='ABSENT_VERIFIED'}
}
$taskRows | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $taskOut 'CLEANUP.json') -Encoding utf8
$taskRows | Select-Object status,path
