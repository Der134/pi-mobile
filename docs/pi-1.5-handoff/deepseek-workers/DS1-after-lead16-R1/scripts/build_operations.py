
import json, os, shutil, hashlib, datetime
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1')
opdir = DELIV/'checks'/'ops'; opdir.mkdir(parents=True, exist_ok=True)
# 1. bring the early direct-run analysis logs over
copied=[]
for p in sorted((ROOT/'checks').glob('raw-*')):
    if p.is_file():
        shutil.copy2(p, opdir/p.name); copied.append(p.name)
print('copied early logs:', len(copied))
# 2. existing wrapper-recorded ops
ops=[]
opsfile = DELIV/'OPERATIONS.jsonl'
if opsfile.exists():
    for line in opsfile.read_text(encoding='utf-8').splitlines():
        line=line.strip()
        if line:
            try: ops.append(json.loads(line))
            except Exception: pass
print('wrapper-recorded ops:', len(ops))
def mtime(p):
    p=Path(p)
    return datetime.datetime.fromtimestamp(p.stat().st_mtime).astimezone().isoformat() if p.exists() else None
recon = [
 {'opId':'env-verify','kind':'command','entry':'Run-DS1.cmd python -X utf8 -B Verify-Environment.py',
  'argv':['cmd.exe','/d','/c','D:\\PiAndroidDispatch\\pi-1.5-final-20261106\\Run-DS1.cmd','python','-X','utf8','-B','D:\\PiAndroidDispatch\\pi-1.5-final-20261106\\Verify-Environment.py'],
  'cwd':'D:\\PiAndroidDispatch\\pi-1.5-final-20261106','exit':0,'logPath':'checks/ENV-VERIFY.json','reconstructed':True},
 {'opId':'analyze-host-events','kind':'command','entry':'Run-DS1.cmd python scripts/analyze_events.py',
  'argv':['python','-X','utf8','-B','scripts/analyze_events.py'],'cwd':str(ROOT),'exit':0,
  'logPath':'checks/ops/raw-analyze-events.stdout.txt','reconstructed':True},
 {'opId':'inspect-prior-artifacts','kind':'command','argv':['python','-X','utf8','-B','scripts/inspect_prior_artifacts.py'],
  'cwd':str(ROOT),'exit':0,'logPath':'checks/ops/raw-inspect-prior.stdout.txt','reconstructed':True},
 {'opId':'ratio-cache-probe','kind':'command','argv':['python','-X','utf8','-B','scripts/check_ratio_cache.py'],
  'cwd':str(ROOT),'exit':0,'logPath':'checks/ops/raw-ratio-cache.stdout.txt','reconstructed':True},
 {'opId':'deletion-diff','kind':'command','argv':['python','-X','utf8','-B','scripts/deletion_diff.py'],
  'cwd':str(ROOT),'exit':0,'logPath':'checks/ops/raw-deletion-diff.stdout.txt','reconstructed':True},
 {'opId':'external-deletion-scan','kind':'command','argv':['python','-X','utf8','-B','scripts/external_deletion.py'],
  'cwd':str(ROOT),'exit':0,'logPath':'checks/ops/raw-external-deletion.stdout.txt','reconstructed':True},
 {'opId':'seal-recheck','kind':'command','argv':['python','-X','utf8','-B','scripts/seal_recheck.py'],
  'cwd':str(ROOT),'exit':0,'logPath':'checks/ops/raw-seal-recheck.stdout.txt','reconstructed':True},
 {'opId':'patch-verify-run1-failed-crlf','kind':'command','argv':['python','-X','utf8','-B','scripts/patch_verify.py'],
  'cwd':str(ROOT),'exit':1,'logPath':'checks/ops/raw-patch-verify.stdout.txt',
  'note':'first attempt failed strict context because the reader collapsed CRLF in the patch; the patch itself is CRLF-content. Re-ran byte-level.','reconstructed':True},
 {'opId':'zip-survey + flutter --version','kind':'commands','argv':['python -X utf8 -B scripts/zip_survey.py','F:\\flutter-sdk\\bin\\flutter.bat --version'],
  'cwd':str(ROOT),'exit':0,'logPath':'checks/ops/raw-zip-survey.stdout.txt / checks/ops/raw-flutter-version.txt','reconstructed':True},
 {'opId':'entry-demo-victim-alone','kind':'command','argv':['pwsh','entry/Run-IsolatedHostCase.ps1','-AppDir repo/app','-TestFile test/host/leader_settings_closeout_test.dart','-NamePattern <victim>','-Phase r1demo'],
  'cwd':str(ROOT),'exit':0,'logPath':'checks/ops/real-victim-alone-entry.json','reconstructed':True},
 {'opId':'delivery-copying','kind':'filesystem','argv':['Copy-Item checks/ops, checks/iso-results, checks/*.json, probes, patches, scripts -> delivery'],
  'cwd':str(ROOT),'exit':0,'logPath':None,'reconstructed':True},
]
for r in recon:
    r['stdoutLog'] = r.pop('logPath', None)
    if r.get('stdoutLog'):
        p = DELIV/r['stdoutLog'].split(' / ')[0]
        r['logMtime'] = mtime(p)
    r['startedAt'] = None
for r in recon: ops.append(r)
opsfile.write_text('\n'.join(json.dumps(o, ensure_ascii=False) for o in ops)+'\n', encoding='utf-8')
print('OPERATIONS.jsonl entries:', len(ops))
print('sample wrapper entry keys:', sorted(ops[0].keys()))
# 3. sanity: which ops have logs that exist
missing=[]
for o in ops:
    lp = o.get('stdoutLog')
    if lp:
        p = DELIV/lp
        if not p.exists(): missing.append(lp)
print('ops whose log is missing in delivery:', missing)
