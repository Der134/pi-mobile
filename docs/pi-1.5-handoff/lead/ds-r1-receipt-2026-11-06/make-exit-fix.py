import difflib
import hashlib
import json
from pathlib import Path

out = Path(__file__).parent
source = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1/entry/Run-IsolatedHostCase.ps1')
before = source.read_bytes()
eol = '\r\n' if b'\r\n' in before else '\n'
text = before.decode('utf-8-sig').replace('\r\n','\n')
text = text.replace("$ErrorActionPreference = 'Stop'", "$ErrorActionPreference = 'Stop'\nif ([string]::IsNullOrWhiteSpace($NamePattern)) { throw 'An exact nonempty case name is required; whole-file execution is refused' }")
text = text.replace("$argv += @('--plain-name', $NamePattern)", "$argv += @('--name', ('^' + [regex]::Escape($NamePattern) + '$'))")
text = text.replace('result = $null; doneMs = $null', 'result = $null; doneMs = $null; hidden = $false')
text = text.replace('$c.doneMs = $e.time', '$c.doneMs = $e.time; $c.hidden = [bool]$e.hidden')
end = "$summary | ConvertTo-Json -Depth 6 -Compress"
if text.count(end)!=1:
    raise ValueError('Runner tail changed')
text = text.replace(end, '''$visibleCases = @($cases | Where-Object { -not $_.hidden })
$singleCase = $visibleCases.Count -eq 1 -and $visibleCases[0].name -ceq $NamePattern
$casePassed = $singleCase -and $visibleCases[0].result -eq 'success' -and $null -ne $visibleCases[0].doneMs
$passed = -not $timedOut -and $p.ExitCode -eq 0 -and $success -and $casePassed -and $leaked.Count -eq 0
$summary['exactlyOneRequestedCase'] = $singleCase
$summary['passed'] = $passed
$summary['processScope'] = 'Global new Dart PID observations are not proof of owned descendant termination; that audit gate remains open'
$summary | ConvertTo-Json -Depth 6 -Compress
if ($timedOut) { exit 124 }
if (-not $passed) { exit 1 }
exit 0''')
after = text.replace('\n',eol).encode('utf-8')
(out/'Run-IsolatedHostCase-exit-fix.ps1').write_bytes(after)
patch = ''.join(difflib.unified_diff(before.decode('utf-8-sig').replace('\r\n','\n').splitlines(True),
    text.splitlines(True),fromfile='a/entry/Run-IsolatedHostCase.ps1',tofile='b/entry/Run-IsolatedHostCase.ps1'))
(out/'DS1-exit-gate.patch').write_text(patch,encoding='utf-8')
(out/'DS1-EXIT-FIX.json').write_text(json.dumps({'sourceSha256':hashlib.sha256(before).hexdigest(),
    'candidateSha256':hashlib.sha256(after).hexdigest(), 'scope':'Exit/selector gate only; original sealed delivery untouched. Owned process tree/hard-timeout proof remains DS1-R2 work.'},indent=2)+'\n',encoding='utf-8')
print('Wrote separate runner exit/selector correction candidate; no runtime case executed.')
