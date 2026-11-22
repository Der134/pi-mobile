param(
  [Parameter(Mandatory=$true)][string]$OpId,
  [Parameter(Mandatory=$true)][string]$Body,
  [string]$OpsFile = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1\OPERATIONS.jsonl',
  [string]$LogDir  = 'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537\checks\ops'
)
$ErrorActionPreference='Stop'
$root = 'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537'
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$cmdFile = Join-Path $root ("ops\" + $OpId + ".cmd")
New-Item -ItemType Directory -Force -Path (Join-Path $root 'ops') | Out-Null
$lines = @('@echo off', $Body, 'exit /b %errorlevel%')
Set-Content -LiteralPath $cmdFile -Value $lines -Encoding ascii
$out = Join-Path $LogDir ($OpId + '.stdout.txt')
$err = Join-Path $LogDir ($OpId + '.stderr.txt')
$started = (Get-Date).ToString('o')
$sw = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/d','/c','D:\PiAndroidDispatch\pi-1.5-final-20261106\Run-DS1.cmd',$cmdFile -NoNewWindow -Wait -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
$sw.Stop()
$rec = [ordered]@{
  opId = $OpId
  startedAt = $started
  finishedAt = (Get-Date).ToString('o')
  seconds = [math]::Round($sw.Elapsed.TotalSeconds,3)
  entry = 'D:\PiAndroidDispatch\pi-1.5-final-20261106\Run-DS1.cmd'
  scriptFile = $cmdFile
  body = ($Body -replace "\s+",' ').Trim()
  cwd = $root
  exit = $p.ExitCode
  stdoutLog = $out
  stderrLog = $err
  env = [ordered]@{ TEMP=$env:TEMP; TMP=$env:TMP; TMPDIR=$env:TMPDIR; PI_ANDROID_WORKSPACE_ROOT=$env:PI_ANDROID_WORKSPACE_ROOT }
}
$json = ($rec | ConvertTo-Json -Compress -Depth 5)
Add-Content -LiteralPath $OpsFile -Value $json -Encoding utf8
Write-Output ("OP " + $OpId + " exit=" + $p.ExitCode + " seconds=" + $sw.Elapsed.TotalSeconds)
