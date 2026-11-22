import json,re,struct,subprocess,sys,xml.etree.ElementTree as ET
from pathlib import Path
out=Path(__file__).resolve().parent
name,label=sys.argv[1:3]
logs=out/('click-'+name); logs.mkdir()
adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.google.android.permissioncontroller';rows=[]
def run(n,args):
 p=subprocess.run(args,capture_output=True,timeout=60);(logs/(n+'.stdout')).write_bytes(p.stdout);(logs/(n+'.stderr')).write_bytes(p.stderr)
 rows.append({'name':n,'argv':args,'exit':p.returncode});(logs/'commands.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 if p.returncode:raise SystemExit(n+' failed')
 return p.stdout
f=run('focus',[adb,'-s',serial,'shell','dumpsys window']).decode(errors='replace')
if not any(pkg in line for line in f.splitlines() if 'mCurrentFocus' in line):raise SystemExit('wrong foreground')
image=run('screenshot',[adb,'-s',serial,'exec-out','screencap','-p'])
if image[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',image[16:24])!=(1080,1920):raise SystemExit('invalid screenshot')
run('dump',[adb,'-s',serial,'shell','uiautomator dump /sdcard/c2r4-click.xml'])
xml=run('tree',[adb,'-s',serial,'shell','cat /sdcard/c2r4-click.xml'])
root=ET.fromstring(xml)
if not any('Allow PiPocket to send you notifications?' == n.get('text') for n in root.iter()): raise SystemExit('not the debug app notification dialog')
nodes=[n for n in root.iter() if n.get('clickable')=='true' and (n.get('text')==label or n.get('content-desc')==label)]
if len(nodes)!=1:raise SystemExit('need exactly one clickable matching node; found '+str(len(nodes)))
b=list(map(int,re.findall(r'\d+',nodes[0].get('bounds',''))))
if len(b)!=4:raise SystemExit('bad bounds')
x=(b[0]+b[2])//2;y=(b[1]+b[3])//2
run('tap',[adb,'-s',serial,'shell',f'input tap {x} {y}'])
print('clicked',label,x,y)