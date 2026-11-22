# DS1-R4: self-created fixture tree for the real host test, copied from the read-only R3 script with
# argv-only differences (same assertion set: pinned pi.tgz/npm.tgz hashes, no user data, fresh directories).
$ErrorActionPreference = 'Stop'
$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3'
$src = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3/scripts/prep-fixtures-r3.py'
$dst = Join-Path $Root 'scripts/prep-fixtures-r4.py'
Copy-Item -LiteralPath $src -Destination $dst -Force
$repo = Join-Path $Root 'repo'
$fixtures = Join-Path $Root 'fixtures'
$node = 'D:/Programs/nodejs/node.exe'
$outJson = Join-Path $Root 'checks/FIXTURES-REAL-R4.json'
if (Test-Path -LiteralPath $fixtures) { throw ('fixture root already exists; refusing to reuse: ' + $fixtures) }
$p = Start-Process -FilePath 'python' -ArgumentList @('-X', 'utf8', '-B', $dst, $repo, $fixtures, $node, $outJson) -NoNewWindow -Wait -PassThru
$rec = [ordered]@{
  source = $src; sourceSha256 = (Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToLower()
  copy = $dst; copySha256 = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLower()
  changes = 'none except argv values (R4 task root paths); assertion/safety logic identical'
  argv = @('-X', 'utf8', '-B', $dst, $repo, $fixtures, $node, $outJson)
  exit = $p.ExitCode; fixturesRoot = $fixtures; casesJson = (Join-Path $fixtures 'cases.json')
  casesJsonPresent = (Test-Path -LiteralPath (Join-Path $fixtures 'cases.json'))
  tempDir = [IO.Path]::GetTempPath()
}
$rec | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $Root 'checks/FIXTURES-REAL-PREP-R4.json') -Encoding utf8
Write-Output ('PREP-REAL-FIXTURES exit=' + $p.ExitCode + ' casesJson=' + $rec.casesJsonPresent + ' temp=' + $rec.tempDir)
exit $p.ExitCode
