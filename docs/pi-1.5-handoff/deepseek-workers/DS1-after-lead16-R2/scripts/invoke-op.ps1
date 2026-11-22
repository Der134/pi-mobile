param(
  [Parameter(Mandatory=$true)][string]$OpId,
  [Parameter(Mandatory=$true)][string]$Body,
  [string]$OpsFile = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2\OPERATIONS.jsonl',
  [string]$LogDir  = 'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754\checks\ops'
)
$ErrorActionPreference='Stop'
$root = 'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $root 'ops') | Out-Null
$cmdFile = Join-Path $root ("ops\" + $OpId + ".cmd")
Set-Content -LiteralPath $cmdFile -Value @('@echo off', $Body, 'exit /b %errorlevel%') -Encoding ascii
$out = Join-Path $LogDir ($OpId + '.stdout.txt')
$err = Join-Path $LogDir ($OpId + '.stderr.txt')
$started = (Get-Date).ToString('o')
$sw = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d','/c','D:\PiAndroidDispatch\pi-1.5-r1-review-20261106\Run-DS1.cmd',$cmdFile -NoNewWindow -Wait -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
$sw.Stop()
$rec = [ordered]@{
  opId = $OpId; startedAt = $started; finishedAt = (Get-Date).ToString('o')
  seconds = [math]::Round($sw.Elapsed.TotalSeconds,3)
  entry = 'D:\PiAndroidDispatch\pi-1.5-r1-review-20261106\Run-DS1.cmd'
  scriptFile = $cmdFile; body = ($Body -replace '\s+',' ').Trim(); cwd = $root
  exit = $p.ExitCode; stdoutLog = $out; stderrLog = $err
  env = [ordered]@{ TEMP=$env:TEMP; TMP=$env:TMP; TMPDIR=$env:TMPDIR; PI_ANDROID_WORKSPACE_ROOT=$env:PI_ANDROID_WORKSPACE_ROOT }
}
Add-Content -LiteralPath $OpsFile -Value ($rec | ConvertTo-Json -Compress -Depth 5) -Encoding utf8
Write-Output ("OP " + $OpId + " exit=" + $p.ExitCode + " seconds=" + $sw.Elapsed.TotalSeconds)
