import difflib
import hashlib
import json
from pathlib import Path

out=Path(__file__).parent
source=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2/entry/Run-IsolatedHostCase.ps1')
raw=source.read_bytes()
before=raw.decode('utf-8-sig').replace('\r\n','\n')
needle="Emit-And-Exit 0 'exactly one requested case ran in its own process, passed, and the owned tree was verified gone'"
if before.count(needle)!=1: raise ValueError('Final gate changed')
after=before.replace(needle,"if ($null -eq $summary.exit -or [int]$summary.exit -ne 0) { Emit-And-Exit 6 'the root process exit was missing or nonzero despite successful machine events' }\n"+needle)
eol='\r\n' if b'\r\n' in raw else '\n'
candidate=after.replace('\n',eol).encode('utf-8')
(out/'Run-IsolatedHostCase-root-exit-fix.ps1').write_bytes(candidate)
(out/'DS1-root-exit.patch').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/entry/Run-IsolatedHostCase.ps1',tofile='b/entry/Run-IsolatedHostCase.ps1')),encoding='utf-8')
(out/'DS1-EXIT-CORRECTION.json').write_text(json.dumps({'source':str(source),'sourceSha256':hashlib.sha256(raw).hexdigest(),
 'candidateSha256':hashlib.sha256(candidate).hexdigest(),'scope':'Late root exit guard only; ownership and process observation still require DS1-R3. Original sealed script untouched.'},indent=2)+'\n',encoding='utf-8')
print('Wrote separate root-exit guard candidate')
