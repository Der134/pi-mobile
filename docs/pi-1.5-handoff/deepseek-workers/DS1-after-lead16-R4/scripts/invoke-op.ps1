param(
  [Parameter(Mandatory = $true)][string]$OpId,
  [string]$Body = '',
  [string]$ScriptFile = '',
  [string]$ExtraArgs = '',
  [string]$OpsFile = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3/OPERATIONS.jsonl',
  [string]$LogDir = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3/runs/ops'
)
$ErrorActionPreference = 'Stop'
if ([string]::IsNullOrWhiteSpace($Body)) {
  if ([string]::IsNullOrWhiteSpace($ScriptFile)) { throw 'one of -Body or -ScriptFile is required' }
  $Body = 'pwsh.exe -NoProfile -File "' + $ScriptFile + '"'
  if (-not [string]::IsNullOrWhiteSpace($ExtraArgs)) { $Body += ' ' + $ExtraArgs }
}
$root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3'
$entry = 'D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2\Run-DS1.cmd'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $root 'ops') | Out-Null
$cmdFile = Join-Path $root ('ops\' + $OpId + '.cmd')
Set-Content -LiteralPath $cmdFile -Value @('@echo off', $Body, 'exit /b %errorlevel%') -Encoding ascii
$out = Join-Path $LogDir ($OpId + '.stdout.txt')
$err = Join-Path $LogDir ($OpId + '.stderr.txt')
$started = (Get-Date).ToString('o')
$sw = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d', '/c', $entry, $cmdFile -NoNewWindow -Wait -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
$sw.Stop()
$rec = [ordered]@{
  opId = $OpId; startedAt = $started; finishedAt = (Get-Date).ToString('o'); seconds = [math]::Round($sw.Elapsed.TotalSeconds, 3)
  entry = $entry; scriptFile = $cmdFile; body = ($Body -replace '\s+', ' ').Trim()
  cwd = $root; exit = $p.ExitCode; exitCode = $p.ExitCode; stdoutLog = $out; stderrLog = $err
  env = [ordered]@{ TEMP = $env:TEMP; TMP = $env:TMP; TMPDIR = $env:TMPDIR; PI_ANDROID_WORKSPACE_ROOT = $env:PI_ANDROID_WORKSPACE_ROOT }
}
Add-Content -LiteralPath $OpsFile -Value ($rec | ConvertTo-Json -Compress -Depth 5) -Encoding utf8
Write-Output ('OP ' + $OpId + ' exit=' + $p.ExitCode + ' seconds=' + $sw.Elapsed.TotalSeconds)
if ($p.ExitCode -ne 0) {
  Write-Output '---- stdout tail ----'
  Get-Content -LiteralPath $out -Tail 20 -ErrorAction SilentlyContinue | Write-Output
  Write-Output '---- stderr tail ----'
  Get-Content -LiteralPath $err -Tail 20 -ErrorAction SilentlyContinue | Write-Output
}
exit $p.ExitCode
