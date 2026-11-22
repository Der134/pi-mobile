import io
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
from PIL import Image

out = Path(__file__).resolve().parent
serial = json.loads((out / 'avd-run.json').read_text())['serial']
adb = r'D:\Android\sdk\platform-tools\adb.exe'
pkg = 'com.pipocket.pipoc.debug'
command = '/cd /data/user/0/com.pipocket.pipoc.debug/files/c2r5-project'
rows = []
def run(name, args):
    p = subprocess.run([adb,'-s',serial,*args],capture_output=True,timeout=30)
    rows.append({'name':name,'argv':[adb,'-s',serial,*args],'exit':p.returncode})
    (out / ('mark2-workspace-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('mark2-workspace-' + name + '.stderr')).write_bytes(p.stderr)
    (out / 'mark2-workspace-commands.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    if p.returncode: raise RuntimeError(name)
    return p.stdout
def snapshot(name):
    focus = run(name+'-focus',['shell','dumpsys','window']).decode(errors='replace')
    current = next((line for line in focus.splitlines() if 'mCurrentFocus=' in line),'')
    if pkg not in current: raise RuntimeError('wrong foreground: '+current)
    image = run(name+'-screenshot',['exec-out','screencap','-p'])
    if Image.open(io.BytesIO(image)).size != (1080,1920): raise RuntimeError('unexpected screen size')
    (out / ('mark2-workspace-'+name+'.png')).write_bytes(image)
    run(name+'-dump',['shell','uiautomator','dump','/sdcard/c2r5-workspace.xml'])
    xml = run(name+'-xml',['exec-out','cat','/sdcard/c2r5-workspace.xml'])
    (out / ('mark2-workspace-'+name+'.xml')).write_bytes(xml)
    return ET.fromstring(xml)
def center(n):
    a=list(map(int,re.findall(r'\d+',n.get('bounds'))))
    return str((a[0]+a[2])//2),str((a[1]+a[3])//2)
if run('avd',['emu','avd','name']).decode().splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
tree = snapshot('before-focus')
nodes = [n for n in tree.iter('node') if n.get('class')=='android.widget.EditText' and n.get('clickable')=='true']
if len(nodes)!=1: raise RuntimeError('composer not unique')
run('focus-composer',['shell','input','tap',*center(nodes[0])])
run('type-command',['shell','input','text',command.replace(' ','%s')])
tree = snapshot('before-send')
edit = [n for n in tree.iter('node') if n.get('class')=='android.widget.EditText']
if len(edit)!=1 or edit[0].get('text') != command: raise RuntimeError('input text mismatch')
send = [n for n in tree.iter('node') if n.get('content-desc')=='发送' and n.get('clickable')=='true' and n.get('enabled')=='true']
if len(send)!=1: raise RuntimeError('send unavailable')
run('send',['shell','input','tap',*center(send[0])])
print('submitted local workspace command')
