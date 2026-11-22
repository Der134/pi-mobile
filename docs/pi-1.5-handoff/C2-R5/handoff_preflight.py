import hashlib
import io
import json
from pathlib import Path
import subprocess
from datetime import datetime, timezone
from PIL import Image

out=Path(__file__).resolve().parent/'handoff-20261105'
out.mkdir(exist_ok=True)
adb=Path(r'D:\Android\sdk\platform-tools\adb.exe')
rows=[]
def run(name,args,save_stdout=True):
    p=subprocess.run([str(adb),*args],capture_output=True,timeout=30)
    if save_stdout: (out/(name+'.stdout')).write_bytes(p.stdout)
    (out/(name+'.stderr')).write_bytes(p.stderr)
    rows.append({'name':name,'argv':[str(adb),*args],'exit':p.returncode})
    return p
devices=run('devices',['devices','-l'])
if devices.returncode: raise RuntimeError('ADB enumeration failed')
results={}
for name,serial in [('phone','3B1647011PA00000'),('tablet','02888C1205441540')]:
    focus=run(name+'-focus',['-s',serial,'shell','dumpsys','window'])
    if focus.returncode: results[name]={'state':'unknown','reason':'focus command failed'}; continue
    line=next((x.strip() for x in focus.stdout.decode(errors='replace').splitlines() if 'mCurrentFocus=' in x),'')
    if 'com.pipocket.pipoc/' not in line:
        results[name]={'state':'occupied_or_unknown','focus':line,'device_input':False}
        continue
    screenshot=run(name+'-screen',['-s',serial,'exec-out','screencap','-p'],save_stdout=False)
    if screenshot.returncode: raise RuntimeError(name+' screen failed')
    size=Image.open(io.BytesIO(screenshot.stdout)).size
    if name=='tablet' and size!=(3200,2136): raise RuntimeError('unexpected tablet screenshot size '+repr(size))
    results[name]={'state':'foreground_gate_passed','focus':line,'screenshot_dimensions':size,'screenshot_sha256':hashlib.sha256(screenshot.stdout).hexdigest(),'device_input':False}
result={'utc':datetime.now(timezone.utc).isoformat(),'adb_path':str(adb),'adb_sha256':hashlib.sha256(adb.read_bytes()).hexdigest(),'devices':results,'commands':rows}
(out/'preflight.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result,indent=2))
