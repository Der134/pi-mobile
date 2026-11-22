import pathlib,subprocess,xml.etree.ElementTree as E,io,re,json
from PIL import Image
out=pathlib.Path(__file__).parent/'tablet-install-observation'
base=[r'D:\Android\sdk\platform-tools\adb.exe','-s','02888C1205441540']
def call(x):return subprocess.run(base+x,capture_output=True,check=True,timeout=40)
def focus():
 text=call(['shell','dumpsys','window']).stdout.decode('utf8','replace')
 return next((v for v in text.splitlines() if 'mCurrentFocus=' in v),'')
f=focus()
if 'com.miui.securitycenter' not in f or 'AdbInstallActivity' not in f:raise SystemExit('USB install prompt not foreground; no click')
img=call(['exec-out','screencap','-p']).stdout
size=Image.open(io.BytesIO(img)).size
if size not in ((2136,3200),(3200,2136)):raise SystemExit('size mismatch')
tmp='/data/local/tmp/probe-c3-tablet-install-confirm.xml'
try:
 call(['shell','uiautomator','dump',tmp])
 xml=call(['exec-out','cat',tmp]).stdout
finally:subprocess.run(base+['shell','rm','-f',tmp],capture_output=True)
root=E.fromstring(xml[xml.find(b'<?xml'):]);nodes=list(root.iter('node'))
vals=[n.attrib.get('text','') for n in nodes]
buttons=[n for n in nodes if n.attrib.get('text')=='继续安装' and n.attrib.get('clickable')=='true' and n.attrib.get('enabled')=='true']
if 'USB安装提示' not in vals or 'PiPocket' not in vals or len(buttons)!=1:raise SystemExit('unexpected dialog; no click')
if 'AdbInstallActivity' not in focus():raise SystemExit('foreground changed; no click')
(out/'before-confirm.png').write_bytes(img);(out/'before-confirm.xml').write_bytes(xml)
b=list(map(int,re.findall(r'\d+',buttons[0].attrib['bounds'])));x=(b[0]+b[2])//2;y=(b[1]+b[3])//2
call(['shell','input','tap',str(x),str(y)])
(out/'confirm.json').write_text(json.dumps({'focus':f.strip(),'action':'继续安装','coordinates':[x,y],'size':size},ensure_ascii=False,indent=2),encoding='utf8')
print('confirmed normal USB installation')
