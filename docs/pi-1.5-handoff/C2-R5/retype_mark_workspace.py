import io
import json
from pathlib import Path
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from PIL import Image

out=Path(__file__).resolve().parent
serial=json.loads((out/'avd-run.json').read_text())['serial']
adb=r'D:\Android\sdk\platform-tools\adb.exe'
pkg='com.pipocket.pipoc.debug'
expected='/cd /data/user/0/com.pipocket.pipoc.debug/files/c2r5-project'
rows=[]
def run(name,args):
    p=subprocess.run([adb,'-s',serial,*args],capture_output=True,timeout=30)
    rows.append({'name':name,'argv':[adb,'-s',serial,*args],'exit':p.returncode})
    (out/('mark-retype-'+name+'.stdout')).write_bytes(p.stdout)
    (out/('mark-retype-'+name+'.stderr')).write_bytes(p.stderr)
    (out/'mark-retype-commands.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    if p.returncode: raise RuntimeError(name)
    return p.stdout
def snapshot(name):
    focus=run(name+'-focus',['shell','dumpsys','window']).decode(errors='replace')
    line=next((s for s in focus.splitlines() if 'mCurrentFocus=' in s),'')
    if pkg not in line: raise RuntimeError('wrong foreground')
    image=run(name+'-screen',['exec-out','screencap','-p'])
    if Image.open(io.BytesIO(image)).size!=(1080,1920): raise RuntimeError('wrong screenshot dimensions')
    run(name+'-dump',['shell','uiautomator','dump','/sdcard/c2r5-retype.xml'])
    return ET.fromstring(run(name+'-xml',['exec-out','cat','/sdcard/c2r5-retype.xml']))
if run('avd',['emu','avd','name']).decode().splitlines()[0]!='pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
tree=snapshot('before-clear')
edit=[n for n in tree.iter('node') if n.get('class')=='android.widget.EditText' and n.get('focused')=='true']
if len(edit)!=1 or edit[0].get('text')!='cd /data/user/0/com.p': raise RuntimeError('unexpected composer')
run('select-all',['shell','input','keycombination','KEYCODE_CTRL_LEFT','KEYCODE_A'])
run('delete',['shell','input','keyevent','KEYCODE_DEL'])
time.sleep(2)
tokens=['/cd','%s','/da','ta/','use','r/0','/co','m.p','ipo','cke','t.p','ipo','c.d','ebu','g/f','ile','s/c','2r5','-pr','oje','ct']
for i,token in enumerate(tokens):
    run('type-%02d'%i,['shell','input','text',token])
    time.sleep(.35)
tree=snapshot('before-send')
edit=[n for n in tree.iter('node') if n.get('class')=='android.widget.EditText']
if len(edit)!=1 or edit[0].get('text')!=expected: raise RuntimeError('command mismatch: '+repr(edit[0].get('text') if edit else None))
send=[n for n in tree.iter('node') if n.get('content-desc')=='发送' and n.get('clickable')=='true' and n.get('enabled')=='true']
if len(send)!=1: raise RuntimeError('send unavailable')
b=list(map(int,re.findall(r'\d+',send[0].get('bounds'))))
run('send',['shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2)])
print('submitted validated local workspace command')
