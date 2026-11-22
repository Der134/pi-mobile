$ErrorActionPreference = 'Continue'
$T = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds1-after-lead16-20261106-023458'
$D = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16'
Set-Location $D
Write-Output '### S8 full original host suite (9 files / 34 cases) on final bytes ###'
python -X utf8 run-host-suite.py $T suite1-host "$D\checks\raw"
Write-Output ("SUITE_EXIT " + $LASTEXITCODE)
python -X utf8 parse-machine.py "$D\checks\raw\host.stdout.jsonl" "$D\checks\raw\host-PARSED.json"
Write-Output '### S9 MCP interleave on final helper bytes ###'
python -X utf8 "$D\interleave\mcp-lock-probe-exact.py" green $T "$T\repo"
Write-Output ("MCP_EXIT " + $LASTEXITCODE)
Write-Output '### S10 four actual CLI contracts on the frozen bundle ###'
python -X utf8 "$D\interleave\run-cli-probes.py" green "$T\fixtures\pristine\pi-apk"
Write-Output ("CLI_EXIT " + $LASTEXITCODE)
Write-Output '### QUEUE4 DONE ###'
