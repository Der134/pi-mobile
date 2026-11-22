$ErrorActionPreference = 'Stop'
$packetPath = Split-Path -Parent $PSScriptRoot
$expectedPath = 'C:\Users\12648\AppData\Local\Temp\pipocket-C1-R4-followup-a1dca4781fa245e4ace1dc2c6b1fb29c'
$taskPath = [IO.Path]::GetFullPath($expectedPath)
$tempPrefix = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\') + '\'
if ($taskPath -ne $expectedPath -or -not $taskPath.StartsWith($tempPrefix,[StringComparison]::OrdinalIgnoreCase)) { throw 'Exact owned temporary scope check failed' }
$item = Get-Item -LiteralPath $taskPath
if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'Owned root is unexpectedly a link' }
python -X utf8 (Join-Path $PSScriptRoot 'verify.py') $packetPath
if ($LASTEXITCODE -ne 0) { throw 'Archive verification failed; retain owned root' }
$record = [ordered]@{ classification='FACT'; ownRoot=$taskPath; archiveVerified=$true; absoluteScopeVerified=$true; priorDeniedRootsTouched=$false; originalC1R4DeniedRootRetried=$false; startedUtc=[DateTime]::UtcNow.ToString('o'); command='Remove-Item -LiteralPath exact ownRoot -Recurse -Force'; cwd=(Get-Location).Path; deletionExecuted=$false }
try {
  $record.deletionExecuted=$true
  Remove-Item -LiteralPath $taskPath -Recurse -Force
  $record.exitCode=0
  $record.status='removed'
} catch {
  $record.exitCode=1
  $record.status='retained-cleanup-error'
  $record.error=$_.Exception.Message
}
$record.existsAfter=Test-Path -LiteralPath $taskPath
$record.finishedUtc=[DateTime]::UtcNow.ToString('o')
$record | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $packetPath 'CLEANUP.json') -Encoding utf8
$record | ConvertTo-Json -Depth 6
exit $record.exitCode
