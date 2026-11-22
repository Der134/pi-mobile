$ErrorActionPreference = 'Stop'
$root = 'D:\PiAndroidTemp\workspaces\codex-integration-58e79cf5bd8447fa'
$expected = 'D:\PiAndroidTemp\workspaces\codex-integration-58e79cf5bd8447fa'
$resolved = (Resolve-Path -LiteralPath $root).ProviderPath
if ($resolved -ne $expected) { throw '任务根路径不符' }
$link = Join-Path $root 'probe-red2\support\pihome\sessions'
$outside = Join-Path $root 'probe-red2\outside'
if (-not ((Get-Item -LiteralPath $link -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw '测试链接状态不符' }
Remove-Item -LiteralPath $link -Force
if ((Test-Path -LiteralPath $link) -or -not (Test-Path -LiteralPath $outside)) { throw '测试链接清理状态不符' }
Remove-Item -LiteralPath $root -Recurse -Force
$absent = -not (Test-Path -LiteralPath $root)
if (-not $absent) { throw '任务根仍存在' }
$result = @{root=$root; resolved=$resolved; junctionRemoved=$true; outsideSurvivedJunctionRemoval=$true; rootAbsent=$absent} | ConvertTo-Json
$outputPath = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\ds2-r6-direct-fix-2026-11-06\integration\CLEANUP.json'
[IO.File]::WriteAllText($outputPath, $result, [Text.UTF8Encoding]::new($false))
Write-Output $result
