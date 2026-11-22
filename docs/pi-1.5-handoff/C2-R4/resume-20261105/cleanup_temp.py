import json,os,shutil,subprocess,tempfile
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf8').strip())
baseline=Path((out/'baseline/location.txt').read_text(encoding='utf8').strip())
root=Path(tempfile.gettempdir()).resolve()
for p,prefix in [(task,'pipocket-c2-r4-resume-'),(baseline,'pipocket-C2-R4-resume-baseline-')]:
 if p.resolve().parent!=root or not p.name.startswith(prefix):raise SystemExit('unsafe path: '+str(p))
adb=r'D:\Android\sdk\platform-tools\adb.exe'
d=subprocess.run([adb,'devices','-l'],capture_output=True,timeout=30)
(out/'cleanup-devices-final.stdout').write_bytes(d.stdout);(out/'cleanup-devices-final.stderr').write_bytes(d.stderr)
if d.returncode or b'emulator-5580' in d.stdout:raise SystemExit('owned emulator still active; no cleanup')
v=json.loads((out/'baseline-apk-build.json').read_text())
if not (v['exit']==0 and v['restored']):raise SystemExit('baseline build unfinished; no cleanup')
rows=[]
for p in [task,baseline]:
 try:
  shutil.rmtree(p)
  rows.append({'path':str(p),'removed':not p.exists()})
 except Exception as e:
  rows.append({'path':str(p),'removed':False,'error':repr(e)})
 (out/'cleanup-temp.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
 print(rows[-1],flush=True)
if not all(x['removed'] for x in rows):raise SystemExit(1)
