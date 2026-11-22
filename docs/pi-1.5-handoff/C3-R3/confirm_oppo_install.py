import pathlib,subprocess,xml.etree.ElementTree as E,io,json,re
from PIL import Image
out=pathlib.Path(__file__).parent/'phone-c1-trace-error'
base=[r'D:\Android\sdk\platform-tools\adb.exe','-s','3B1647011PA00000']
def call(x):return subprocess.run(base+x,capture_output=True,check=True,timeout=45)
def focus():
 s=call(['shell','dumpsys','window']).stdout.decode('utf8','replace')
 return next((v for v in s.splitlines() if 'mCurrentFocus=' in v),'')
f=focus()
if 'com.oplus.appdetail' not in f or 'InstallGuideActivity' not in f:raise SystemExit('guide changed; no click')
img=call(['exec-out','screencap','-p']).stdout
if Image.open(io.BytesIO(img)).size!=(1440,3168):raise SystemExit('unexpected size')
tmp='/data/local/tmp/probe-c3-r3-oppo-confirm.xml'
try:
 call(['shell','uiautomator','dump',tmp]);xml=call(['exec-out','cat',tmp]).stdout
finally:subprocess.run(base+['shell','rm','-f',tmp],capture_output=True)
root=E.fromstring(xml[xml.find(b'<?xml'):]);nodes=list(root.iter('node'))
texts=[n.attrib.get('text','') for n in nodes]
buttons=[n for n in nodes if n.attrib.get('text')=='继续安装' and n.attrib.get('clickable')=='true' and n.attrib.get('enabled')=='true']
if 'PiPocket' not in texts or len(buttons)!=1:raise SystemExit('unexpected guide content')
if 'InstallGuideActivity' not in focus():raise SystemExit('foreground changed')
(out/'install-confirm-before.png').write_bytes(img);(out/'install-confirm-before.xml').write_bytes(xml)
b=list(map(int,re.findall(r'\d+',buttons[0].attrib['bounds'])));x=(b[0]+b[2])//2;y=(b[1]+b[3])//2
call(['shell','input','tap',str(x),str(y)])
(out/'install-confirm.json').write_text(json.dumps({'focus':f.strip(),'button':'继续安装','size':[1440,3168],'coordinates':[x,y]},ensure_ascii=False,indent=2),encoding='utf8')
print('confirmed installation normally')
