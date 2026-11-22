$ErrorActionPreference = 'Stop'
$packetPath = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C1-R3'
$expectedPath = 'C:\Users\12648\AppData\Local\Temp\pipocket-C1-R3-f118c53630d24889b61e17a0a48a89fa'
$taskPath = [IO.Path]::GetFullPath($expectedPath)
$tempPrefix = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\') + '\'
if ($taskPath -ne $expectedPath -or -not $taskPath.StartsWith($tempPrefix, [StringComparison]::OrdinalIgnoreCase)) { throw 'Cleanup path is outside the exact owned temporary root' }
$item = Get-Item -LiteralPath $taskPath
if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'Owned root unexpectedly became a link' }
python -X utf8 (Join-Path $packetPath 'scripts/verify-packet-r3.py') $packetPath
if ($LASTEXITCODE -ne 0) { throw 'Archive verification failed; temporary data retained' }
$record = [ordered]@{ task='C1-R3'; ownRoot=$taskPath; archiveVerifiedBeforeDelete=$true; exactAbsoluteScopeVerified=$true; oldC1C1R2C3DeniedRoots='untouched; no retries'; deviceActions=0; visibleTestConfigWritten=0; command='Remove-Item -LiteralPath <exact ownRoot> -Recurse -Force'; cwd=(Get-Location).Path; startedUtc=[DateTime]::UtcNow.ToString('o'); deletionExecuted=$false }
try {
  $record.deletionExecuted = $true
  Remove-Item -LiteralPath $taskPath -Recurse -Force
  $record.status = 'removed'
  $record.exitCode = 0
} catch {
  $record.status = 'retained-cleanup-error'
  $record.exitCode = 1
  $record.error = $_.Exception.Message
}
$record.existsAfter = Test-Path -LiteralPath $taskPath
$record.finishedUtc = [DateTime]::UtcNow.ToString('o')
$record | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $packetPath 'CLEANUP.json') -Encoding utf8
$record | ConvertTo-Json -Depth 8
exit $record.exitCode
