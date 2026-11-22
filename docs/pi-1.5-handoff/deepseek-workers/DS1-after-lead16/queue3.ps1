$ErrorActionPreference = 'Continue'
$T = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds1-after-lead16-20261106-023458'
$D = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16'
$raw = "$D\checks\raw"
Set-Location $D
python -X utf8 ensure-fixtures.py $T "$D\checks" 'D:/Programs/nodejs/node.exe' | Out-Null
foreach ($n in @('probe3-budget', 'probe3-attrib', 'probe3-orphan', 'probe3-recover', 'probe3-guard')) {
  Write-Output ("MKEXP " + $n)
  python -X utf8 mk-exp.py $T $n
}
Write-Output '### S3 probe-budget: real first save, no gate, phase timeline ###'
python -X utf8 run-single-case.py probe-budget $T probe3-budget $raw
Write-Output '### S4 flush attribution: same decode/write code, flush on vs off ###'
python -X utf8 run-single-case.py flush-attribution $T probe3-attrib $raw
Write-Output '### S6 orphan attempt on the genuinely interrupted support ###'
python -X utf8 run-single-case.py orphan-attempt $T probe3-orphan $raw
Write-Output '### S7 orphan recover through the public engine-page reset ###'
python -X utf8 run-single-case.py orphan-recover $T probe3-recover $raw
Write-Output '### S5 guard lifetime probe: three transactions in one isolate ###'
python -X utf8 run-single-case.py probe-guard $T probe3-guard $raw
Write-Output '### QUEUE3 DONE ###'
