
import hashlib, json, subprocess, shutil, time
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2')
R1 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1')
r1 = R1/'entry/Run-IsolatedHostCase.ps1'; r2 = ROOT/'entry/Run-IsolatedHostCase.ps1'
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
print('r1 ends with newline:', r1.read_bytes().endswith(b'\n'), 'lf only:', b'\r\n' not in r1.read_bytes())
print('r2 ends with newline:', r2.read_bytes().endswith(b'\n'), 'lf only:', b'\r\n' not in r2.read_bytes())
stamp = str(int(time.time()))
repo = ROOT/('gitgen2-'+stamp)
(repo/'entry').mkdir(parents=True)
G = ['git','-c','core.autocrlf=false']
def g(*args):
    r = subprocess.run(G + list(args), cwd=str(repo), capture_output=True, text=True)
    if r.returncode != 0: raise SystemExit('git failed: %s %s' % (' '.join(args), r.stderr))
    return r
g('init','-q')
g('config','core.autocrlf','false')
g('config','core.eol','lf')
target = repo/'entry/Run-IsolatedHostCase.ps1'
target.write_bytes(r1.read_bytes())
g('add','-A'); g('-c','user.email=r2@local','-c','user.name=r2','commit','-qm','r1-entry')
target.write_bytes(r2.read_bytes())
diff = g('diff','--no-color','--','entry/Run-IsolatedHostCase.ps1').stdout
if not diff.endswith('\n'): diff += '\n'
patch = DELIV/'patches/tests-tool-isolated-entry-exit-gate.patch'
patch.write_text(diff, encoding='utf-8', newline='')
g('checkout','--','entry/Run-IsolatedHostCase.ps1')
base_after_checkout = sha(target)
chk = subprocess.run(G + ['apply','--check',str(patch)], cwd=str(repo), capture_output=True, text=True)
app = subprocess.run(G + ['apply',str(patch)], cwd=str(repo), capture_output=True, text=True)
post = {
 'patch': str(patch).replace('\\','/'), 'patchSha256': sha(patch), 'patchBytes': patch.stat().st_size,
 'patchHeaderLines': diff.split('\n')[:4],
 'baseFile': {'path': str(r1).replace('\\','/'), 'sha256': sha(r1), 'bytes': r1.stat().st_size, 'restoredToBase': base_after_checkout==sha(r1)},
 'revisedFile': {'path': str(r2).replace('\\','/'), 'sha256': sha(r2), 'bytes': r2.stat().st_size},
 'hunkHeaders': [l for l in diff.split('\n') if l.startswith('@@')],
 'gitApplyCheck': {'exit': chk.returncode, 'stderr': chk.stderr.strip()[:400]},
 'gitApply': {'exit': app.returncode, 'stderr': app.stderr.strip()[:400], 'appliedSha256': sha(target), 'equalsRevised': sha(target)==sha(r2)},
 'scope': 'exit gates + owned-process identity/descendants + self protection + launcher + run-info + cleanup grace; test assertions untouched',
 'generateMethod': 'scratch repo with core.autocrlf=false; R1 committed, R2 written over it, git diff produced the patch',
}
(DELIV/'checks/PATCH-ENTRY-VERIFY.json').write_text(json.dumps(post, ensure_ascii=False, indent=1), encoding='utf-8')
shutil.copy2(r2, DELIV/'patches/after/entry/Run-IsolatedHostCase.ps1')
shutil.copy2(r1, DELIV/'patches/after-before/entry/Run-IsolatedHostCase.ps1')
print(json.dumps({k:post[k] for k in ('patchSha256','hunkHeaders','baseFile','gitApplyCheck','gitApply')}, ensure_ascii=False, indent=1))
