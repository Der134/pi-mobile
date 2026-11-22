
import json, hashlib, shutil, zipfile, subprocess
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R3-20261106-113548'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R3')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
# evidence trees
for rel in ('checks/ops','checks/gates','checks/real-runs','checks/leaf','checks/write-observation'):
    s = ROOT/rel
    if not s.exists(): continue
    for p in s.rglob('*'):
        if p.is_file():
            t = DELIV/rel/p.relative_to(s)
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, t)
for name in ('ENV-VERIFY.json','EXTRACT-R3.json','fixtures-prep-r3.json','FIXTURE-SCRIPT-COPY.json',
             'OWNERSHIP-R3.json','ROOT-EXIT-R3.json','GATE-MATRIX-R3.json','REAL-CASE-RUNS-R3.json'):
    p = ROOT/'checks'/name
    if p.exists(): shutil.copy2(p, DELIV/'checks'/name)
# probes and scripts
for p in sorted((ROOT/'probes').glob('*')):
    if p.is_file(): shutil.copy2(p, DELIV/'probes'/p.name)
for p in sorted((ROOT/'scripts').glob('*')):
    if p.is_file(): shutil.copy2(p, DELIV/'scripts'/p.name)
# input hashes
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
zf = zipfile.ZipFile(ZIP)
inputs = {'sourceZip': {'path': str(ZIP).replace('\\','/'), 'bytes': ZIP.stat().st_size, 'sha256': sha(ZIP), 'members': len(zf.infolist())}, 'engineAssets': {}}
for member, exp in (('app/assets/engine/engine_manifest.json','31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2'),
                    ('app/assets/engine/pi.tgz','0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505'),
                    ('app/assets/engine/npm.tgz','cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866')):
    d = zf.read(member); h = hashlib.sha256(d).hexdigest()
    rec = {'bytes': len(d), 'sha256': h, 'expected': exp, 'matches': h==exp}
    if member.endswith('.json'): rec['parsed'] = json.loads(d.decode('utf-8'))
    inputs['engineAssets'][member] = rec
inputs['repos'] = {}
for name, path in (('pi-mobile','F:/workspace/pi-mobile'),('pipocket','F:/workspace/pi-mobile/pipocket')):
    h = subprocess.run(['git','-C',path,'rev-parse','HEAD'], capture_output=True, text=True).stdout.strip()
    s = subprocess.run(['git','--no-optional-locks','-C',path,'status','--porcelain'], capture_output=True, text=True).stdout
    inputs['repos'][name] = {'path': path, 'head': h, 'dirtyLines': len([l for l in s.splitlines() if l.strip()])}
inputs['note'] = 'HEAD/status read with --no-optional-locks; no repository was written'
(DELIV/'checks/INPUT-HASHES-R3.json').write_text(json.dumps(inputs, ensure_ascii=False, indent=1), encoding='utf-8')
print('inputs ok; engine matches:', {k:v['matches'] for k,v in inputs['engineAssets'].items()})
print('files in delivery so far:', len([p for p in DELIV.rglob('*') if p.is_file()]))
