param(
  [Parameter(Mandatory = $true)][string]$TaskRoot,
  [Parameter(Mandatory = $true)][string]$MirrorApp,
  [Parameter(Mandatory = $true)][string]$Candidate,
  [Parameter(Mandatory = $true)][string]$Serial,
  [ValidateSet('run','attach')][string]$Mode = 'run',
  [string]$LogPrefix = 'flutter-run'
)

$ErrorActionPreference = 'Stop'
$evidence = Join-Path $TaskRoot 'evidence'
$uriFile = Join-Path $TaskRoot 'vm-service.uri'
$stopFile = Join-Path $TaskRoot 'flutter-stop.request'
$wrapper = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd'
$flutter = 'F:\flutter-sdk\bin\flutter.bat'
New-Item -ItemType Directory -Force -Path $evidence | Out-Null
Remove-Item -LiteralPath $uriFile,$stopFile -Force -ErrorAction SilentlyContinue

if ($Mode -eq 'run') {
  $command = '""{0}" "{1}" --no-version-check run --debug --resident --no-devtools --no-pub -d {2} --use-application-binary="{3}" --host-vmservice-port=0 --vmservice-out-file="{4}""' -f $wrapper,$flutter,$Serial,$Candidate,$uriFile
} else {
  $command = '""{0}" "{1}" --no-version-check attach --debug --no-devtools -d {2}"' -f $wrapper,$flutter,$Serial
}
$psi = [System.Diagnostics.ProcessStartInfo]::new()
$psi.FileName = $env:ComSpec
$psi.Arguments = "/d /c $command"
$psi.WorkingDirectory = $MirrorApp
$psi.UseShellExecute = $false
$psi.CreateNoWindow = $true
$psi.RedirectStandardInput = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true

$stdout = [System.IO.StreamWriter]::new((Join-Path $evidence "$LogPrefix.stdout.log"), $false, [System.Text.UTF8Encoding]::new($false))
$stderr = [System.IO.StreamWriter]::new((Join-Path $evidence "$LogPrefix.stderr.log"), $false, [System.Text.UTF8Encoding]::new($false))
$process = [System.Diagnostics.Process]::new()
$process.StartInfo = $psi
$startedAt = [DateTimeOffset]::Now
if (-not $process.Start()) { throw 'Flutter process did not start' }
$process.Id | Set-Content -Encoding ascii (Join-Path $evidence "$LogPrefix.pid")
$PID | Set-Content -Encoding ascii (Join-Path $evidence "$LogPrefix-controller.pid")
@{
  controllerPid = $PID
  processPid = $process.Id
  mode = $Mode
  startedAt = $startedAt.ToString('o')
  workingDirectory = $MirrorApp
  command = $command
  uriFile = $uriFile
} | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 (Join-Path $evidence "$LogPrefix-start.json")

$outTask = $process.StandardOutput.ReadLineAsync()
$errTask = $process.StandardError.ReadLineAsync()
$outEof = $false
$errEof = $false
$quitRequested = $false
$quitAt = $null
$killed = $false
while (-not $process.HasExited -or -not $outEof -or -not $errEof) {
  if ($outTask.IsCompleted) {
    $line = $outTask.GetAwaiter().GetResult()
    if ($null -eq $line) { $outEof = $true } else {
      $stdout.WriteLine($line); $stdout.Flush()
      if (-not (Test-Path -LiteralPath $uriFile)) {
        $match = [regex]::Match($line, 'https?://(?:127\.0\.0\.1|localhost|\[::1\]):[0-9]+/[^\s]+')
        if ($match.Success) { $match.Value | Set-Content -Encoding ascii $uriFile }
      }
      $outTask = $process.StandardOutput.ReadLineAsync()
    }
  }
  if ($errTask.IsCompleted) {
    $line = $errTask.GetAwaiter().GetResult()
    if ($null -eq $line) { $errEof = $true } else {
      $stderr.WriteLine($line); $stderr.Flush()
      $errTask = $process.StandardError.ReadLineAsync()
    }
  }
  if (-not $process.HasExited -and -not $quitRequested -and (Test-Path -LiteralPath $stopFile)) {
    $quitRequested = $true
    $quitAt = [DateTimeOffset]::Now
    $process.StandardInput.WriteLine('q')
    $process.StandardInput.Flush()
  }
  if ($quitRequested -and -not $process.HasExited -and (([DateTimeOffset]::Now - $quitAt).TotalSeconds -gt 10)) {
    $process.Kill($true)
    $killed = $true
  }
  Start-Sleep -Milliseconds 50
}
$process.WaitForExit()
$stdout.Dispose(); $stderr.Dispose()
@{
  processPid = $process.Id
  mode = $Mode
  startedAt = $startedAt.ToString('o')
  endedAt = [DateTimeOffset]::Now.ToString('o')
  exitCode = $process.ExitCode
  quitRequested = $quitRequested
  killed = $killed
} | ConvertTo-Json | Set-Content -Encoding utf8 (Join-Path $evidence "$LogPrefix-exit.json")
