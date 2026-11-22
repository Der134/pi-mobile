import io
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image

out=Path(__file__).resolve().parent
serial=json.loads((out/'avd-run.json').read_text())['serial']
adb=r'D:\Android\sdk\platform-tools\adb.exe'
pkg='com.pipocket.pipoc.debug'
prefix='/cd /data/user/0/com.pipocket.pipoc.debug/fil'
full=prefix+'es/c2r5-project'
rows=[]
def run(name,args):
    p=subprocess.run([adb,'-s',serial,*args],capture_output=True,timeout=30)
    rows.append({'name':name,'argv':[adb,'-s',serial,*args],'exit':p.returncode})
    (out/('mark-resume-'+name+'.stdout')).write_bytes(p.stdout)
    (out/('mark-resume-'+name+'.stderr')).write_bytes(p.stderr)
    (out/'mark-resume-commands.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    if p.returncode: raise RuntimeError(name)
    return p.stdout
def snapshot(name):
    focus=run(name+'-focus',['shell','dumpsys','window']).decode(errors='replace')
    line=next((s for s in focus.splitlines() if 'mCurrentFocus=' in s),'')
    if pkg not in line: raise RuntimeError('wrong foreground')
    image=run(name+'-screen',['exec-out','screencap','-p'])
    if Image.open(io.BytesIO(image)).size!=(1080,1920): raise RuntimeError('wrong screenshot size')
    run(name+'-dump',['shell','uiautomator','dump','/sdcard/c2r5-mark-resume.xml'])
    xml=run(name+'-xml',['exec-out','cat','/sdcard/c2r5-mark-resume.xml'])
    return ET.fromstring(xml)
if run('avd',['emu','avd','name']).decode().splitlines()[0]!='pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
tree=snapshot('before-type')
edit=[n for n in tree.iter('node') if n.get('class')=='android.widget.EditText' and n.get('focused')=='true']
if len(edit)!=1 or edit[0].get('text')!=prefix: raise RuntimeError('unexpected input state')
run('type-remainder',['shell','input','text','es/c2r5-project'])
tree=snapshot('before-send')
edit=[n for n in tree.iter('node') if n.get('class')=='android.widget.EditText']
if len(edit)!=1 or edit[0].get('text')!=full: raise RuntimeError('incomplete command')
send=[n for n in tree.iter('node') if n.get('content-desc')=='发送' and n.get('clickable')=='true' and n.get('enabled')=='true']
if len(send)!=1: raise RuntimeError('send unavailable')
b=list(map(int,re.findall(r'\d+',send[0].get('bounds'))))
run('send',['shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2)])
print('submitted complete local workspace command')
