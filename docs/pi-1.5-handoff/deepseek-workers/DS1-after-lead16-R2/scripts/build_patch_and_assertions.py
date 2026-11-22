
import difflib, hashlib, json, subprocess, shutil, os, time
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2')
for _d in ('checks','patches','patches/after','patches/after-before','entry','probes','scripts'):
    (DELIV/_d).mkdir(parents=True, exist_ok=True)
R1 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1')
r1entry = R1/'entry/Run-IsolatedHostCase.ps1'
r2entry = ROOT/'entry/Run-IsolatedHostCase.ps1'
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
a = r1entry.read_text(encoding='utf-8').split('\n')
b = r2entry.read_text(encoding='utf-8').split('\n')
diff = list(difflib.unified_diff(a, b, 'a/entry/Run-IsolatedHostCase.ps1', 'b/entry/Run-IsolatedHostCase.ps1', lineterm='', n=3))
patch_text = '\n'.join(diff) + '\n'
patch_path = DELIV/'patches/tests-tool-isolated-entry-exit-gate.patch'
patch_path.parent.mkdir(parents=True, exist_ok=True)
patch_path.write_text(patch_text, encoding='utf-8', newline='')
# after image
(DELIV/'patches/after/entry').mkdir(parents=True, exist_ok=True)
shutil.copy2(r2entry, DELIV/'patches/after/entry/Run-IsolatedHostCase.ps1')
(DELIV/'patches/after-before').mkdir(parents=True, exist_ok=True)
shutil.copy2(r1entry, DELIV/'patches/after-before/Run-IsolatedHostCase.ps1')
# git apply --check in a scratch repo that holds the R1 file at the same path
repo = ROOT/('gitcheck-entry-' + str(int(time.time())))
(repo/'entry').mkdir(parents=True)
(repo/'entry/Run-IsolatedHostCase.ps1').write_bytes(r1entry.read_bytes())
subprocess.run(['git','init','-q',str(repo)], check=True)
subprocess.run(['git','-C',str(repo),'add','-A'], check=True)
subprocess.run(['git','-C',str(repo),'-c','user.email=r2@local','-c','user.name=r2','commit','-qm','r1-entry'], check=True)
chk = subprocess.run(['git','-c','core.autocrlf=false','apply','--check',str(patch_path)], cwd=str(repo), capture_output=True, text=True)
app = subprocess.run(['git','-c','core.autocrlf=false','apply',str(patch_path)], cwd=str(repo), capture_output=True, text=True)
after_sha = sha(repo/'entry/Run-IsolatedHostCase.ps1')
r2_sha = sha(r2entry)
post = {
 'patch': str(patch_path).replace('\\','/'), 'patchSha256': sha(patch_path), 'patchBytes': patch_path.stat().st_size,
 'baseFile': {'path': str(r1entry).replace('\\','/'), 'sha256': sha(r1entry), 'bytes': r1entry.stat().st_size},
 'revisedFile': {'path': str(r2entry).replace('\\','/'), 'sha256': r2_sha, 'bytes': r2entry.stat().st_size},
 'gitApplyCheck': {'exit': chk.returncode, 'stderr': chk.stderr.strip()[:300]},
 'gitApply': {'exit': app.returncode, 'stderr': app.stderr.strip()[:300], 'appliedSha256': after_sha, 'equalsRevised': after_sha==r2_sha},
 'hunks': sum(1 for l in diff if l.startswith('@@')),
 'lineEndings': {'base': 'LF' if b'\r\n' not in r1entry.read_bytes() else 'CRLF',
                 'revised': 'LF' if b'\r\n' not in r2entry.read_bytes() else 'CRLF'},
 'scope': 'exit gates + owned-process identity/descendants + self protection + launcher + run-info + cleanup grace; test assertions untouched',
}
(DELIV/'checks/PATCH-ENTRY-VERIFY.json').write_text(json.dumps(post, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps({k:post[k] for k in ('patchSha256','hunks','gitApplyCheck','gitApply','lineEndings')}, ensure_ascii=False, indent=1))

# original assertions: the two candidate test files must still match the frozen zip
import zipfile
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
zf = zipfile.ZipFile(ZIP)
targets = {
 'app/test/host/ds1_r2_exception_host.dart': '2f215dc9a502fc7f874a49caaf7c37f45b95154bbc9386e14b8a81477602bdf5',
 'app/test/host/leader_settings_closeout_test.dart': '62fec0d663079ccc9f297df04862f0b8516aabf039d8767e93f1ef177f562bfe',
}
assertions = {'candidateTestFilesUnchanged': {}}
for rel, exp in targets.items():
    data = zf.read(rel)
    copy = ROOT/'repo'/rel
    assertions['candidateTestFilesUnchanged'][rel] = {
      'zipSha256': hashlib.sha256(data).hexdigest(), 'expected': exp,
      'matchesZip': hashlib.sha256(data).hexdigest()==exp,
      'runTreeSha256': sha(copy) if copy.exists() else None,
      'runTreeMatchesZip': (sha(copy)==hashlib.sha256(data).hexdigest()) if copy.exists() else None,
    }
# the two dispatch candidate patches were NOT applied in this run tree
assertions['dispatchPatchesApplied'] = False
assertions['dispatchPatchesNote'] = 'tests-host-fresh-budget.patch / tests-host-first-save-budget.patch were not applied to the run tree; their bytes are re-hashed below'
assertions['dispatchPatchHashes'] = {
  'tests-host-fresh-budget.patch': sha(Path('D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/tests-host-fresh-budget.patch')),
  'tests-host-first-save-budget.patch': sha(Path('D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/tests-host-first-save-budget.patch')),
}
assertions['newProbeFiles'] = sorted(p.name for p in (ROOT/'repo/app/test/host').glob('r2_gate_*.dart'))
(DELIV/'checks/ORIGINAL-ASSERTIONS.json').write_text(json.dumps(assertions, ensure_ascii=False, indent=1), encoding='utf-8')
print('ORIGINAL-ASSERTIONS:', json.dumps(assertions['candidateTestFilesUnchanged'], ensure_ascii=False))
print('dispatch patches applied?', assertions['dispatchPatchesApplied'])