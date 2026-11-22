
import json, hashlib, shutil, zipfile
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2')
for d in ('checks','checks/ops','checks/entry-runs','checks/real-runs','entry','probes','patches','scripts'):
    (DELIV/d).mkdir(parents=True, exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
# 1. copy evidence trees
for src_dir, dst_dir in (('checks/ops','checks/ops'), ('checks/entry-runs','checks/entry-runs'),
                         ('checks/real-runs','checks/real-runs')):
    s = ROOT/src_dir
    if s.exists():
        for p in s.rglob('*'):
            if p.is_file():
                t = DELIV/dst_dir/p.relative_to(s)
                t.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, t)
# 2. copy top-level checks json
for name in ('ENV-VERIFY.json','EXTRACT-R2.json','fixtures-prep-r2.json','FIXTURE-SCRIPT-COPY.json',
             'ENTRY-GATE-MATRIX.json','REAL-CASE-RUNS.json'):
    p = ROOT/'checks'/name
    if p.exists(): shutil.copy2(p, DELIV/'checks'/name)
# 3. copy probes
for p in sorted((ROOT/'repo/app/test/host').glob('r2_gate_*.dart')):
    shutil.copy2(p, DELIV/'probes'/p.name)
# 4. derived spec + process evidence
m = json.loads((ROOT/'checks/ENTRY-GATE-MATRIX.json').read_text(encoding='utf-8'))
spec = {
 'tool': 'entry/Run-IsolatedHostCase.ps1 (R2)',
 'contract': 'one exact-named case per process; summary JSON on stdout always; exit code carries the verdict',
 'exitCodes': {
   '0': 'exactly one requested case ran, passed, and no owned process survived',
   '1': 'the case did not pass (assertion failure, error, or a test that killed its own process)',
   '2': 'refused before launch (empty/whitespace name, missing flutter, missing app dir or test file, nonpositive hard timeout)',
   '3': 'no test matched the exact name',
   '4': 'the exact name matched more than one test (ambiguous; refused)',
   '5': 'the single matched case name differs from the requested name',
   '6': 'framework did not produce a terminal state (no testDone for the case, or no machine done event)',
   '7': 'owned process cleanup verification failed (a tracked pid with the same creation time is still alive)',
   '124': 'hard timeout hit; the owned tree kill was attempted and every taskkill exit code is recorded'
 },
 'ownership': 'root = the cmd.exe this entry starts (launcher .cmd); descendants polled through Win32_Process ParentProcessId; each tracked pid stores its CreationDate; a pid is only killed when its CreationDate still matches, so PID reuse cannot redirect a kill',
 'selfProtection': 'the entry never kills itself or its ancestors (protected set recorded in protectedProcesses)',
 'notUsed': 'no system-wide dart/flutter_tester set difference; unrelated processes such as the sentinel are never targeted',
 'observedGates': [
   {'id': c['id'], 'exit': c['exit'], 'expected': c['expected'], 'match': c['match'],
    'reason': (c.get('summary') or {}).get('reason')} for c in m['cases']
 ],
 'hardTimeoutEvidence': m['hardTimeout'],
}
(DELIV/'checks/ENTRY-SPEC.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding='utf-8')
proc = {'source': 'checks/ENTRY-GATE-MATRIX.json', 'runs': []}
for c in m['cases']:
    s = c.get('summary') or {}
    proc['runs'].append({
      'id': c['id'], 'exit': c['exit'],
      'rootProcess': s.get('rootProcess'),
      'ownedProcesses': s.get('ownedProcesses'),
      'ownedCount': len(s.get('ownedProcesses') or []),
      'protectedProcesses': s.get('protectedProcesses'),
      'killAttempts': s.get('killAttempts'),
      'stillAliveAfterCleanup': s.get('stillAliveAfterCleanup'),
      'cleanupVerified': s.get('cleanupVerified'),
      'cleanupGraceSec': s.get('cleanupGraceSec'),
      'cleanupWaitSeconds': s.get('cleanupWaitSeconds'),
      'launcher': s.get('launcher'),
      'runInfo': s.get('runInfo'),
      'externalKillAttempts': c.get('externalKillAttempts'),
      'sentinel': c.get('sentinel'),
    })
(DELIV/'checks/PROCESS-EVIDENCE.json').write_text(json.dumps(proc, ensure_ascii=False, indent=1), encoding='utf-8')
# 5. input hashes + repo heads
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
zf = zipfile.ZipFile(ZIP)
inputs = {'sourceZip': {'path': str(ZIP).replace('\\','/'), 'bytes': ZIP.stat().st_size, 'sha256': sha(ZIP), 'members': len(zf.infolist())},
          'engineAssets': {}}
for member, exp in (('app/assets/engine/engine_manifest.json','31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2'),
                    ('app/assets/engine/pi.tgz','0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505'),
                    ('app/assets/engine/npm.tgz','cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866')):
    d = zf.read(member); h = hashlib.sha256(d).hexdigest()
    rec = {'bytes': len(d), 'sha256': h, 'expected': exp, 'matches': h==exp}
    if member.endswith('.json'): rec['parsed'] = json.loads(d.decode('utf-8'))
    inputs['engineAssets'][member] = rec
import subprocess
inputs['repos'] = {}
for name, path in (('pi-mobile','F:/workspace/pi-mobile'),('pipocket','F:/workspace/pi-mobile/pipocket')):
    h = subprocess.run(['git','-C',path,'rev-parse','HEAD'], capture_output=True, text=True).stdout.strip()
    s = subprocess.run(['git','--no-optional-locks','-C',path,'status','--porcelain'], capture_output=True, text=True).stdout
    inputs['repos'][name] = {'path': path, 'head': h, 'dirtyLines': len([l for l in s.splitlines() if l.strip()])}
inputs['note'] = 'HEAD/status read with --no-optional-locks; no repository was written'
(DELIV/'checks/INPUT-HASHES.json').write_text(json.dumps(inputs, ensure_ascii=False, indent=1), encoding='utf-8')
print('inputs:', json.dumps({k:(v['sha256'][:16] if isinstance(v,dict) and 'sha256' in v else v) for k,v in inputs['engineAssets'].items()}, ensure_ascii=False))
print('repos:', json.dumps(inputs['repos'], ensure_ascii=False))
print('gate exits:', [(c['id'], c['exit'], c['match']) for c in m['cases']])
