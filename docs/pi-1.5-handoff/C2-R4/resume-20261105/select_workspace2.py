import json,re,struct,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
out=Path(__file__).resolve().parent;logs=out/'workspace-command2';logs.mkdir()
adb=r'D:\Android\sdk\platform-tools\adb.exe';serial='emulator-5580';pkg='com.pipocket.pipoc.debug';rows=[]
def run(n,args):
 p=subprocess.run(args,capture_output=True,timeout=60);(logs/(n+'.stdout')).write_bytes(p.stdout);(logs/(n+'.stderr')).write_bytes(p.stderr)
 rows.append({'name':n,'argv':args,'exit':p.returncode});(logs/'commands.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
 if p.returncode:raise SystemExit(n+' failed')
 return p.stdout
def inspect(tag):
 f=run(tag+'-focus',[adb,'-s',serial,'shell','dumpsys window']).decode(errors='replace')
 if not any(pkg in x for x in f.splitlines() if 'mCurrentFocus' in x):raise SystemExit('wrong foreground')
 png=run(tag+'-screenshot',[adb,'-s',serial,'exec-out','screencap','-p'])
 if png[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',png[16:24])!=(1080,1920):raise SystemExit('invalid screenshot')
 run(tag+'-dump',[adb,'-s',serial,'shell','uiautomator dump /sdcard/c2r4-workspace.xml'])
 return ET.fromstring(run(tag+'-tree',[adb,'-s',serial,'shell','cat /sdcard/c2r4-workspace.xml']))
def tap(n,node):
 b=list(map(int,re.findall(r'\d+',node.get('bounds',''))))
 if len(b)!=4:raise SystemExit('invalid bounds')
 run(n,[adb,'-s',serial,'shell',f'input tap {(b[0]+b[2])//2} {(b[1]+b[3])//2}'])
root=inspect('before-input')
nodes=[n for n in root.iter() if n.get('class')=='android.widget.EditText']
if len(nodes)!=1:raise SystemExit('ambiguous editor')
tap('tap-editor',nodes[0])
run('type-command',[adb,'-s',serial,'shell','input text /cd%s/data/user/0/com.pipocket.pipoc.debug/files/c2r4-project'])
root=inspect('before-send')
expected='/CD /data/user/0/com.pipocket.pipoc.debug/files/c2r4-project'
edit=[n for n in root.iter() if n.get('class')=='android.widget.EditText']
if len(edit)!=1 or edit[0].get('text')!=expected:raise SystemExit('typed command not verified: '+str([n.get('text') for n in edit]))
send=[n for n in root.iter() if n.get('content-desc')=='发送' and n.get('clickable')=='true']
if len(send)!=1:raise SystemExit('send not available')
tap('tap-send',send[0])
print('submitted local /cd command')