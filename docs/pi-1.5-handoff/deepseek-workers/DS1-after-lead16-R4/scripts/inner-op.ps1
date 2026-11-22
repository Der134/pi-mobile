param(
  [string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3',
  [string]$OpId = '',
  [string]$Body = ''
)
$ErrorActionPreference = 'Stop'
$LogDir = Join-Path $Root 'runs/ops'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$OpsFile = Join-Path $Root 'OPERATIONS.jsonl'
$cmdFile = Join-Path $Root ('ops\' + $OpId + '.cmd')
$l = @('@echo off') + $Body.Split("`n") + @('exit /b %errorlevel%')
Set-Content -LiteralPath $cmdFile -Value $l -Encoding ascii
$out = Join-Path $LogDir ($OpId + '.stdout.txt'); $err = Join-Path $LogDir ($OpId + '.stderr.txt')
$sw = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d', '/c', $cmdFile -NoNewWindow -Wait -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
$sw.Stop()
$rec = [ordered]@{ opId = $OpId; seconds = [math]::Round($sw.Elapsed.TotalSeconds, 3); body = ($Body -replace '\s+', ' ').Trim(); cwd = $Root; exit = $p.ExitCode; stdoutLog = $out; stderrLog = $err; env = [ordered]@{ TEMP = $env:TEMP; TMP = $env:TMP; TMPDIR = $env:TMPDIR; PI_ANDROID_WORKSPACE_ROOT = $env:PI_ANDROID_WORKSPACE_ROOT } }
Add-Content -LiteralPath $OpsFile -Value ($rec | ConvertTo-Json -Compress) -Encoding utf8
Write-Output ('OP ' + $OpId + ' exit=' + $p.ExitCode)
Get-Content -LiteralPath $out -Tail 5 -ErrorAction SilentlyContinue | Write-Output
exit $p.ExitCode
