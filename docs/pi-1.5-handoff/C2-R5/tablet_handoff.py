import io
import hashlib
import json
from pathlib import Path
import subprocess
from PIL import Image

out=Path(__file__).resolve().parent
adb=r'D:\Android\sdk\platform-tools\adb.exe'
serial='02888C1205441540'
pkg='com.pipocket.pipoc'
rows=[]
def run(name,args):
    p=subprocess.run([adb,*args],capture_output=True,timeout=30)
    (out/('tablet-'+name+'.stdout')).write_bytes(p.stdout)
    (out/('tablet-'+name+'.stderr')).write_bytes(p.stderr)
    rows.append({'name':name,'argv':[adb,*args],'exit':p.returncode})
    if p.returncode: raise RuntimeError(name)
    return p.stdout
run('devices',['devices','-l'])
focus=run('focus',['-s',serial,'shell','dumpsys','window']).decode(errors='replace')
line=next((x.strip() for x in focus.splitlines() if 'mCurrentFocus=' in x),'')
if pkg not in line: raise RuntimeError('foreground safety gate failed: '+line)
package=run('package',['-s',serial,'shell','dumpsys','package',pkg]).decode(errors='replace')
ime=run('ime',['-s',serial,'shell','settings','get','secure','default_input_method']).decode(errors='replace').strip()
shot_args=[adb,'-s',serial,'exec-out','screencap','-p']
shot=subprocess.run(shot_args,capture_output=True,timeout=30)
rows.append({'name':'screen','argv':shot_args,'exit':shot.returncode})
if shot.returncode: raise RuntimeError('screen')
image=shot.stdout
size=Image.open(io.BytesIO(image)).size
if size!=(3200,2136): raise RuntimeError('unexpected screenshot dimensions: '+repr(size))
version=[x.strip() for x in package.splitlines() if 'versionName=' in x or 'versionCode=' in x]
result={'serial':serial,'focus':line,'screenshot_dimensions':size,'screenshot_sha256':hashlib.sha256(image).hexdigest(),'version_lines':version,'default_input_method':ime,'commands':rows,'device_input_or_package_write':False,'scope':'read-only C2 handoff check'}
(out/'tablet-handoff.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
