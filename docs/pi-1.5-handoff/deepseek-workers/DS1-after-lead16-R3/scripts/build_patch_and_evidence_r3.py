
import hashlib, json, subprocess, shutil, time, zipfile
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R3-20261106-113548'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3')
R2 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2')
for d in ('checks','checks/ops','checks/gates','checks/real-runs','checks/leaf','checks/write-observation','entry','patches/after/entry','patches/after-before/entry','probes','scripts'):
    (DELIV/d).mkdir(parents=True, exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
base = R2/'entry/Run-IsolatedHostCase.ps1'
rev = ROOT/'entry/Run-IsolatedHostCase-R3.ps1'
stamp = str(int(time.time()))
repo = ROOT/('gitgen-r3-'+stamp)
(repo/'entry').mkdir(parents=True)
target = repo/'entry/Run-IsolatedHostCase.ps1'
target.write_bytes(base.read_bytes())
G=['git','-c','core.autocrlf=false']
def g(*a):
    r=subprocess.run(G+list(a), cwd=str(repo), capture_output=True, text=True)
    if r.returncode!=0: raise SystemExit('git failed: %s :: %s' % (' '.join(a), r.stderr))
    return r
g('init','-q'); g('config','core.autocrlf','false'); g('config','core.eol','lf')
g('add','-A'); g('-c','user.email=r3@local','-c','user.name=r3','commit','-qm','r2-entry')
target.write_bytes(rev.read_bytes())
diff = g('diff','--no-color','--','entry/Run-IsolatedHostCase.ps1').stdout
if not diff.endswith('\n'): diff += '\n'
patch = DELIV/'patches/tests-tool-isolated-entry-ownership-job.patch'
patch.write_text(diff, encoding='utf-8', newline='')
g('checkout','--','entry/Run-IsolatedHostCase.ps1')
restored = sha(target)==sha(base)
chk = subprocess.run(G+['apply','--check',str(patch)], cwd=str(repo), capture_output=True, text=True)
app = subprocess.run(G+['apply',str(patch)], cwd=str(repo), capture_output=True, text=True)
post = {
 'patch': str(patch).replace('\\','/'), 'patchSha256': sha(patch), 'patchBytes': patch.stat().st_size,
 'base': {'path': str(base).replace('\\','/'), 'sha256': sha(base), 'bytes': base.stat().st_size, 'restoredAfterCheckout': restored},
 'revised': {'path': str(rev).replace('\\','/'), 'sha256': sha(rev), 'bytes': rev.stat().st_size},
 'hunks': [l for l in diff.split('\n') if l.startswith('@@')],
 'gitApplyCheck': {'exit': chk.returncode, 'stderr': chk.stderr.strip()[:400]},
 'gitApply': {'exit': app.returncode, 'stderr': app.stderr.strip()[:400], 'appliedSha256': sha(target), 'equalsRevised': sha(target)==sha(rev)},
 'scope': 'ownership generation proof, explicit observation failure, job object + handshake, tree-only refusal, root exit gate; no test assertions touched',
}
(DELIV/'checks/PATCH-ENTRY-VERIFY-R3.json').write_text(json.dumps(post, ensure_ascii=False, indent=1), encoding='utf-8')
shutil.copy2(rev, DELIV/'entry/Run-IsolatedHostCase.ps1')
shutil.copy2(rev, DELIV/'patches/after/entry/Run-IsolatedHostCase.ps1')
shutil.copy2(base, DELIV/'patches/after-before/entry/Run-IsolatedHostCase.ps1')
print(json.dumps({k:post[k] for k in ('patchSha256','hunks','gitApplyCheck','gitApply')}, ensure_ascii=False, indent=1))

# original assertions: candidate test files untouched; dispatch budget patches not applied
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
zf = zipfile.ZipFile(ZIP)
targets = {'app/test/host/ds1_r2_exception_host.dart':'2f215dc9a502fc7f874a49caaf7c37f45b95154bbc9386e14b8a81477602bdf5',
           'app/test/host/leader_settings_closeout_test.dart':'62fec0d663079ccc9f297df04862f0b8516aabf039d8767e93f1ef177f562bfe'}
a = {'candidateTestFiles': {}, 'dispatchPatchesApplied': False}
for rel, exp in targets.items():
    data = zf.read(rel); h = hashlib.sha256(data).hexdigest()
    copy = ROOT/'repo'/rel
    a['candidateTestFiles'][rel] = {'zipSha256': h, 'expected': exp, 'matchesZip': h==exp,
        'runTreeSha256': sha(copy) if copy.exists() else None,
        'runTreeMatchesZip': (sha(copy)==h) if copy.exists() else None}
a['dispatchPatches'] = {
 'tests-host-fresh-budget.patch': sha(Path('D:/PiAndroidDispatch/pi-1.5-ds12-r2-review-20261106/tests-host-fresh-budget.patch')),
 'tests-host-first-save-budget.patch': sha(Path('D:/PiAndroidDispatch/pi-1.5-ds12-r2-review-20261106/tests-host-first-save-budget.patch'))}
a['note'] = 'the two 240 s budget patches were not applied to the run tree; the 120 s gate is untouched'
(DELIV/'checks/ORIGINAL-ASSERTIONS-R3.json').write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding='utf-8')
print('assertions:', json.dumps(a['candidateTestFiles'], ensure_ascii=False)[:400])

# corrections (item 7) + spec + process evidence
m = json.loads((ROOT/'checks/GATE-MATRIX-R3.json').read_text(encoding='utf-8'))
spec = {
 'tool': 'entry/Run-IsolatedHostCase.ps1 (R3)',
 'exitCodes': {
  '0':'one exact case passed, job-owned tree verified gone',
  '1':'case failed (failure/error/self-kill)',
  '2':'preflight refusal',
  '3':'no exact-name match',
  '4':'exact name matched more than one test',
  '5':'matched name differs from requested',
  '6':'no terminal state / machine failure / root exit missing or nonzero',
  '7':'cleanup verification failed',
  '8':'process observation or root identity failure (a failed query is never an empty table)',
  '9':'controlled-scope refusal (job unavailable, tree-only timeout, or unproven descendants)',
  '124':'hard timeout with the job terminated and verified empty'},
 'ownership': 'job object owns the tree; adoption additionally requires the parent row CURRENT CreationDate to equal the registered generation and the child creation to be >= the parent generation',
 'observed': [{'id':c['id'],'exit':c['exit'],'expected':c['expected'],'match':c['match'],'reason':(c.get('summary') or {}).get('reason')} for c in m['cases']],
 'leafObservations': m['leafObservations'],
}
(DELIV/'checks/ENTRY-SPEC-R3.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding='utf-8')
proc = {'source':'checks/GATE-MATRIX-R3.json','runs':[]}
for c in m['cases']:
    s=c.get('summary') or {}
    proc['runs'].append({'id':c['id'],'exit':c['exit'],'rootProcess':s.get('rootProcess'),
      'job':s.get('job'),'ownedProcesses':s.get('ownedProcesses'),'ownedCount':len(s.get('ownedProcesses') or []),
      'killAttempts':s.get('killAttempts'),'stillAliveAfterCleanup':s.get('stillAliveAfterCleanup'),
      'cleanupVerified':s.get('cleanupVerified'),'observationFailed':s.get('observationFailed'),
      'unprovenDescendants':s.get('unprovenDescendants'),'rejectedReusedParents':s.get('rejectedReusedParents'),
      'runnerPath':s.get('runnerPath'),'injectedFault':s.get('injectedFault')})
(DELIV/'checks/PROCESS-EVIDENCE-R3.json').write_text(json.dumps(proc, ensure_ascii=False, indent=1), encoding='utf-8')

corr = {
 'background': 'R2 review copy corrections (item 7); the R2 sealed delivery is read-only and unchanged',
 'items': [
  {'subject':'matrix victim case duration','r2Claim':'242 ms','actualFromOriginalMachineStream':'the R2 matrix machine stream shows 3023-2956 = 67 ms','status':'FACT: the 242 ms figure was taken from the summary row, not from the machine deltas; 67 ms is the machine-timed duration for that run'},
  {'subject':'173 ms victim','r2Claim':'174 ms was presented next to the matrix victim','actualFromOriginalMachineStream':'the 173 ms run is a different real-asset victim run (r2-real-victim-after-normal), not the matrix victim','status':'FACT: two different runs were mixed in one sentence'},
  {'subject':'cleanupVerified=true count','r2Claim':'eight scenarios have cleanupVerified=true','actualFromOriginalMachineStream':'seven launched scenarios have true; the empty-name refusal never launched anything and reports null','status':'FACT: corrected to seven launched / one null'},
  {'subject':'exit coverage','r2Claim':'eight scenarios cover the exit codes','actualFromOriginalMachineStream':'the R2 eight scenarios did not produce exit 5 or exit 7','status':'FACT: eight scenarios are not full exit coverage; R3 adds 8 and 9 and keeps 5/7 unreached-by-real-path notes'},
  {'subject':'+8 s write observation','r2Claim':'no writes after kill, from stdout only','actualFromOriginalMachineStream':'R2 kept stdout lines but not the observed file','status':'FACT: R3 archives the observed file, both hashes and the sampling instants under checks/write-observation/'}
 ],
}
(DELIV/'checks/CORRECTIONS-R3.json').write_text(json.dumps(corr, ensure_ascii=False, indent=1), encoding='utf-8')
print('spec/corrections/process evidence written')
