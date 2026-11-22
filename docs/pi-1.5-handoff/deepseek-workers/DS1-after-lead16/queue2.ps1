$ErrorActionPreference = 'Continue'
$T = 'C:\Users\12648\AppData\Local\Temp\pipocket-ds1-after-lead16-20261106-023458'
$D = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16'
Set-Location $D
$roots = @('probe2-budget', 'probe2-attrib', 'probe2-orphan', 'probe2-orphan-recover', 'probe2-guard')
foreach ($n in $roots) {
  $p = Join-Path $T $n
  if (-not (Test-Path $p)) {
    Write-Output ("MKEXP " + $n)
    python -X utf8 mk-exp.py $T $n
    Write-Output ("MKEXP_EXIT " + $LASTEXITCODE)
  } else {
    Write-Output ("EXISTS " + $n)
  }
}
New-Item -ItemType Directory -Force -Path (Join-Path $T 'repo\app\test\probe') | Out-Null
foreach ($f in @('ds1_budget_probe_test.dart', 'ds1_guard_probe_test.dart', 'ds1_orphan_probe_test.dart')) {
  Remove-Item (Join-Path $T 'repo\app\test\host' + '\' + $f) -Force -ErrorAction SilentlyContinue
  Copy-Item (Join-Path $D $f) (Join-Path $T 'repo\app\test\probe' + '\' + $f) -Force
}
$raw = Join-Path $D 'checks\raw'
Write-Output '### S3 probe-budget: real first save, no gate, phase timeline ###'
python -X utf8 run-single-case.py probe-budget $T probe2-budget $raw
Write-Output '### S4 flush attribution: same decode/write code, flush on vs off ###'
python -X utf8 run-single-case.py flush-attribution $T probe2-attrib $raw
Write-Output '### S6 orphan attempt on the genuinely interrupted support ###'
python -X utf8 run-single-case.py orphan-attempt $T probe2-orphan $raw
Write-Output '### S7 orphan recover through the public engine-page reset ###'
python -X utf8 run-single-case.py orphan-recover $T probe2-orphan-recover $raw
Write-Output '### S5 guard lifetime probe: three transactions in one isolate ###'
python -X utf8 run-single-case.py probe-guard $T probe2-guard $raw
Write-Output '### QUEUE2 DONE ###'
