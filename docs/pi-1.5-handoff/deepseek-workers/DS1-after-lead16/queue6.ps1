$ErrorActionPreference = 'Continue'
$T = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds1-after-lead16-20261106-023458'
$D = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16'
$raw = "$D\checks\raw"
Set-Location $D
python -X utf8 ensure-fixtures.py $T "$D\checks" 'D:/Programs/nodejs/node.exe' | Out-Null
Write-Output '### S11 MCP interleave on final helper bytes ###'
python -X utf8 "$D\interleave\mcp-lock-final.py" green "$T\fixtures\pristine\pi-apk" "$T\mcp-work" "$T\repo"
Write-Output ("MCP_EXIT " + $LASTEXITCODE)
Write-Output '### S12 four actual CLI contracts on the frozen bundle ###'
New-Item -ItemType Directory -Force -Path "$T\cli-work" | Out-Null
python -X utf8 "$D\interleave\run-cli-probes.py" green "$T\fixtures\pristine\pi-apk"
Write-Output ("CLI_EXIT " + $LASTEXITCODE)
Write-Output '### S13 full host suite again with engine-module present ###'
python -X utf8 mk-suite-root.py $T suite2-host 'D:/Programs/nodejs/node.exe'
python -X utf8 run-host-suite.py $T suite2-host "$raw"
Write-Output ("SUITE_EXIT " + $LASTEXITCODE)
python -X utf8 parse-machine.py "$raw\host.stdout.jsonl" "$raw\host-PARSED.json"
Write-Output '### QUEUE6 DONE ###'
