import subprocess,sys,re,xml.etree.ElementTree as ET
from pathlib import Path
root=Path(__file__).parent
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','emulator-5580']
def run(*args):return subprocess.check_output([*adb,*args]).decode('utf-8',errors='replace')
focus=run('shell','dumpsys','window');assert any('mCurrentFocus' in l and 'com.pipocket.pipoc.debug/' in l for l in focus.splitlines()),'foreground guard failed'
import json
subprocess.run(['C:/Users/12648/AppData/AndroidCLI/android.exe','layout','--device','emulator-5580','--full','--output',str(root/'latest-layout.json')],check=True,stdout=subprocess.DEVNULL)
nodes=[]
def walk(x):
 if isinstance(x,list):
  for e in x:walk(e)
 elif isinstance(x,dict):
  nodes.append(x)
  for k in ['children','content']:walk(x.get(k,[]))
walk(json.loads((root/'latest-layout.json').read_text(encoding='utf-8')))
if len(sys.argv)>1:
 key=sys.argv[1]
 candidates=[n for n in nodes if n.get('class')=='android.widget.EditText'] if key=='--input' else [n for n in nodes if n.get('text')==key or n.get('content-desc')==key]
 assert len(candidates)==1,[(n.get('text'),n.get('content-desc'),n.get('bounds')) for n in candidates]
 n=candidates[0];x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds')))
 run('shell','input','tap',str((x1+x2)//2),str((y1+y2)//2));print('tapped',key,n.get('bounds'))
 if key=='--input':run('shell','input','text',sys.argv[2].replace(' ','%s'))
else:
 for n in nodes:
  if n.get('text') or n.get('content-desc'): print(n.get('text'),n.get('content-desc'),n.get('bounds'))
