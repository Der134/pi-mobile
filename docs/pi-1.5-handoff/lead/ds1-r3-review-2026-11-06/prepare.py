import difflib
import hashlib
import json
from pathlib import Path

out=Path(__file__).parent
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
m=json.loads((root/'SHA256.json').read_text(encoding='utf-8'))
for _ in range(2):
    for row in m['entries']:
        p=root/row['path']
        p.resolve().relative_to(root.resolve())
        if sha(p)!=row['sha256'] or p.stat().st_size!=row['bytes']: raise ValueError('Input mismatch: '+str(p))
listed={r['path'] for r in m['entries']}
actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
if len(listed)!=len(m['entries']) or actual-listed!={'SHA256.json','checks/SEAL-VERIFY-FINAL.json'}: raise ValueError('Unexpected member scope')
seal=json.loads((root/'checks/SEAL-VERIFY-FINAL.json').read_text(encoding='utf-8'))
if seal['manifestSha256']!=sha(root/'SHA256.json'): raise ValueError('Final seal binding mismatch')
(out/'INPUT-VERIFY.json').write_text(json.dumps({'input':str(root),'manifestSha256':sha(root/'SHA256.json'),
 'listedMembers':len(listed),'actualFiles':len(actual),'doubleReadMismatches':0,'finalSealBindsManifest':True,
 'excluded':{n:sha(root/n) for n in sorted(actual-listed)}},indent=2)+'\n',encoding='utf-8')
source=root/'entry/Run-IsolatedHostCase.ps1'
raw=source.read_bytes()
before=raw.decode('utf-8-sig').replace('\r\n','\n')
needle="if ($summary.observationFailed) { Emit-And-Exit 8 ('process observation failed during the run: ' + $summary.observationError) }"
if before.count(needle)!=1: raise ValueError('Exit gate changed')
guard='''
if ($summary.job.assigned) {
  if ($summary.job.killOnClose -ne $true) { Emit-And-Exit 9 'job kill-on-close was not confirmed; process control is not accepted' }
  if ($timedOut) {
    if ($summary.job.terminated -ne $true -or $null -eq $summary.job.activeAfterTerminate -or [int]$summary.job.activeAfterTerminate -ne 0 -or $summary.cleanupVerified -ne $true) {
      Emit-And-Exit 7 'hard-timeout cleanup was not confirmed by successful job termination, zero active processes and owned-process verification'
    }
  } else {
    if ($null -eq $summary.job.activeAfterRun) { Emit-And-Exit 8 'final job active-process query was unavailable' }
    if ([int]$summary.job.activeAfterRun -gt 0 -and ($summary.job.leftoverTerminated -ne $true -or $null -eq $summary.job.activeAfterLeftoverCleanup -or [int]$summary.job.activeAfterLeftoverCleanup -ne 0)) {
      Emit-And-Exit 7 'leftover job processes were not confirmed terminated and absent'
    }
  }
}
'''
after=before.replace(needle,needle+guard)
candidate=after.replace('\n','\r\n' if b'\r\n' in raw else '\n').encode('utf-8')
(out/'Run-IsolatedHostCase-job-gate-fix.ps1').write_bytes(candidate)
(out/'DS1-job-result-gates.patch').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/entry/Run-IsolatedHostCase.ps1',tofile='b/entry/Run-IsolatedHostCase.ps1')),encoding='utf-8')
(out/'CORRECTION.json').write_text(json.dumps({'source':str(source),'sourceSha256':sha(source),
 'candidateSha256':hashlib.sha256(candidate).hexdigest(),'scope':'Exit checks for recorded job API outcomes only; launch handshake, fresh signals and lifecycle error paths still require DS1-R4.'},indent=2)+'\n',encoding='utf-8')
print(json.dumps({'listed':len(listed),'actual':len(actual),'inputMatch':True,'candidateCreated':True}))
