$ErrorActionPreference = 'Continue'
$T = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds1-after-lead16-20261106-023458'
$D = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16'
$raw = "$D\checks\raw"
Set-Location $D
python -X utf8 ensure-fixtures.py $T "$D\checks" 'D:/Programs/nodejs/node.exe' | Out-Null
Copy-Item "$D\ds1_orphan_probe_test.dart" "$T\repo\app\test\probe\ds1_orphan_probe_test.dart" -Force
python -X utf8 mk-exp.py $T probe4-recover | Out-Null
Write-Output '### S7b orphan recover with the support directory bound (probe fix) ###'
python -X utf8 run-single-case.py orphan-recover $T probe4-recover $raw
Write-Output '### S8 full original host suite (9 files / 34 cases) on final bytes ###'
python -X utf8 run-host-suite.py $T suite1-host "$raw"
Write-Output ("SUITE_EXIT " + $LASTEXITCODE)
python -X utf8 parse-machine.py "$raw\host.stdout.jsonl" "$raw\host-PARSED.json"
Write-Output '### S9 MCP interleave on final helper bytes ###'
python -X utf8 "$D\interleave\mcp-lock-probe-exact.py" green $T "$T\repo"
Write-Output ("MCP_EXIT " + $LASTEXITCODE)
Write-Output '### S10 four actual CLI contracts on the frozen bundle ###'
python -X utf8 "$D\interleave\run-cli-probes.py" green "$T\fixtures\pristine\pi-apk"
Write-Output ("CLI_EXIT " + $LASTEXITCODE)
Write-Output '### QUEUE5 DONE ###'
