
import hashlib, json, zipfile, subprocess
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1')
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
zf = zipfile.ZipFile(ZIP)
out = {'sourceZip': {'path': str(ZIP).replace('\\','/'), 'bytes': ZIP.stat().st_size,
        'sha256': hashlib.sha256(ZIP.read_bytes()).hexdigest(), 'members': len(zf.infolist())},
       'engineAssets': {}}
for member in ('app/assets/engine/engine_manifest.json','app/assets/engine/pi.tgz','app/assets/engine/npm.tgz'):
    d = zf.read(member)
    rec = {'bytes': len(d), 'sha256': hashlib.sha256(d).hexdigest()}
    if member.endswith('.json'):
        try: rec['parsed'] = json.loads(d.decode('utf-8'))
        except Exception as e: rec['parseError'] = str(e)
    out['engineAssets'][member] = rec
repo = Path('F:/workspace/pi-mobile')
heads={}
for name, path in (('pi-mobile','F:/workspace/pi-mobile'), ('pipocket','F:/workspace/pi-mobile/pipocket')):
    p = Path(path)
    if not (p/'.git').exists():
        heads[name] = {'path': path, 'git': 'absent'}
        continue
    h = subprocess.run(['git','-C',str(p),'rev-parse','HEAD'], capture_output=True, text=True)
    s = subprocess.run(['git','--no-optional-locks','-C',str(p),'status','--porcelain'], capture_output=True, text=True)
    heads[name] = {'path': path, 'head': h.stdout.strip(), 'dirtyLines': len([l for l in s.stdout.splitlines() if l.strip()]),
                   'statusSample': [l for l in s.stdout.splitlines() if l.strip()][:5]}
out['repos'] = heads
out['note'] = 'HEAD/status read with --no-optional-locks; no repository was written'
(DELIV/'checks'/'INPUT-HASHES.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out, ensure_ascii=False, indent=1)[:2600])
