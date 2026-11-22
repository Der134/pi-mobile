param([Parameter(Mandatory)][string]$Root)
$ErrorActionPreference='Stop'
function Set-Content {
  [CmdletBinding()]
  param([string]$LiteralPath,[Parameter(ValueFromPipeline)]$Value,[string]$Encoding)
  process {
    if ($LiteralPath.EndsWith('.run-info.json')) {
      New-Item -ItemType Directory -Path $LiteralPath -ErrorAction Stop|Out-Null
    }
    Microsoft.PowerShell.Management\Set-Content -LiteralPath $LiteralPath -Value $Value -Encoding $Encoding -ErrorAction Stop
  }
}
$env:STUB_CASE='r4 controlled case';$env:STUB_EXIT='0';$env:STUB_LEAK='0'
& (Join-Path $Root 'entry/Run-IsolatedHostCase-R4.ps1') -AppDir (Join-Path $Root 'repo/app') -TestFile 'test/host/leader_settings_closeout_test.dart' -NamePattern 'r4 controlled case' -Phase iofault -HardTimeoutSec 30 -CleanupGraceSec 5 -ResultDir (Join-Path $Root 'checks/io-fault') -RunnerPath (Join-Path $Root 'probes/stub-events.cmd')
exit $LASTEXITCODE
