import json,re,struct,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
out=Path(__file__).resolve().parent;logs=out/'workspace-submit';logs.mkdir()
adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug';rows=[]
def run(n,args):
 p=subprocess.run(args,capture_output=True,timeout=60);(logs/(n+'.stdout')).write_bytes(p.stdout);(logs/(n+'.stderr')).write_bytes(p.stderr)
 rows.append({'name':n,'argv':args,'exit':p.returncode});(logs/'commands.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 if p.returncode:raise SystemExit(n+' failed')
 return p.stdout
f=run('focus',[adb,'-s',serial,'shell','dumpsys window']).decode(errors='replace')
if not any(pkg in x for x in f.splitlines() if 'mCurrentFocus' in x):raise SystemExit('wrong foreground')
png=run('screenshot',[adb,'-s',serial,'exec-out','screencap','-p'])
if png[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',png[16:24])!=(1080,1920):raise SystemExit('invalid screenshot')
run('dump',[adb,'-s',serial,'shell','uiautomator dump /sdcard/c2r4-workspace2.xml'])
root=ET.fromstring(run('tree',[adb,'-s',serial,'shell','cat /sdcard/c2r4-workspace2.xml']))
edit=[n for n in root.iter() if n.get('class')=='android.widget.EditText']
expected='/CD /data/user/0/com.pipocket.pipoc.debug/files/c2r4-project'
if len(edit)!=1 or edit[0].get('text')!=expected:raise SystemExit('command mismatch')
nodes=[n for n in root.iter() if n.get('content-desc')=='发送' and n.get('clickable')=='true']
if len(nodes)!=1:raise SystemExit('send unavailable')
b=list(map(int,re.findall(r'\d+',nodes[0].get('bounds',''))))
if len(b)!=4:raise SystemExit('bad bounds')
run('tap',[adb,'-s',serial,'shell',f'input tap {(b[0]+b[2])//2} {(b[1]+b[3])//2}'])
print('submitted uppercase local CD, parser lowercases command name')
