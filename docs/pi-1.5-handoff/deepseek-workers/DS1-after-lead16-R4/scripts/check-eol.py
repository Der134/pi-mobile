"""Diagnose line endings / patch applicability for the leader's exit-gate patch."""
import hashlib
from pathlib import Path

DISPATCH = Path('D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2')
R3 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3/entry/Run-IsolatedHostCase.ps1')
PATCH = DISPATCH / 'DS1-job-result-gates.patch'
CAND = DISPATCH / 'Run-IsolatedHostCase-job-gate-fix.ps1'

for name, p in (('R3entry', R3), ('patch', PATCH), ('candidate', CAND)):
    b = p.read_bytes()
    print(name, 'bytes=', len(b), 'crlf=', b.count(b'\r\n'), 'bareLF=', b.count(b'\n') - b.count(b'\r\n'), 'sha=', hashlib.sha256(b).hexdigest())

base = R3.read_bytes()
cand = CAND.read_bytes()
patch = PATCH.read_bytes()
base_lf = base.replace(b'\r\n', b'\n')
cand_lf = cand.replace(b'\r\n', b'\n')
patch_lf = patch.replace(b'\r\n', b'\n')
print('base_lf==cand_lf?', base_lf == cand_lf)
print('patch first lines:', patch.split(b'\n')[:4])
print('base first line:', base.split(b'\n')[:1], 'has CR at eol?', b'\r\n' in base)
print('patch lines count crlf-normalized:', patch_lf.count(b'\n'))
# Is the patch a clean no-op prefix/suffix relation on normalized content?
import difflib
bl = base_lf.decode('utf-8').splitlines(keepends=True)
cl = cand_lf.decode('utf-8').splitlines(keepends=True)
ud = list(difflib.unified_diff(bl, cl, fromfile='a/entry/Run-IsolatedHostCase.ps1', tofile='b/entry/Run-IsolatedHostCase.ps1', n=3))
print('normalized unified diff lines:', len(ud))
gen = ''.join(ud).encode('utf-8').replace(b'\r\n', b'\n')
print('patch_lf == generated normalized diff?', patch_lf == gen)
print('--- generated diff ---')
print(''.join(ud))
