# Observation only: candidates are never killed by a command-line scan.
function Get-DS1ResidualCandidates([object[]]$Rows, [string]$Root, [int]$ObserverPid) {
  $byId = @{}
  foreach ($row in $Rows) { $byId[[int]$row.ProcessId] = $row }
  if (-not $byId.ContainsKey($ObserverPid)) { throw 'Observer missing from current process snapshot' }
  $protectedIds = @{}
  $cursor = $ObserverPid
  while ($cursor -gt 0 -and $byId.ContainsKey($cursor) -and -not $protectedIds.ContainsKey($cursor)) {
    $protectedIds[$cursor] = $true
    $cursor = [int]$byId[$cursor].ParentProcessId
  }
  $base = [IO.Path]::GetFullPath($Root).Replace('\','/').TrimEnd('/').ToLowerInvariant()
  $prefixes = @(($base+'/probes/'), ($base+'/entry/'), ($base+'/checks/'), ($base+'/ops/'))
  foreach ($row in $Rows) {
    if ($protectedIds.ContainsKey([int]$row.ProcessId) -or -not $row.CommandLine) { continue }
    $line = ([string]$row.CommandLine).Replace('\','/').ToLowerInvariant()
    foreach ($prefix in $prefixes) {
      if ($line.Contains($prefix)) { $row; break }
    }
  }
}
