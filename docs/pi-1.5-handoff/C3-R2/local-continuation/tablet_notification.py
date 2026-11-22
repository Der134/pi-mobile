import subprocess,pathlib,xml.etree.ElementTree as E,io,re,json
from PIL import Image
out=pathlib.Path(__file__).parent/'tablet-case'
a=r'D:\Android\sdk\platform-tools\adb.exe'; base=[a,'-s','02888C1205441540']
def call(x):return subprocess.run(base+x,capture_output=True,check=True)
def focus():
 r=call(['shell','dumpsys','window']).stdout.decode('utf8','replace')
 return next((l for l in r.splitlines() if 'mCurrentFocus=' in l),'')
f=focus()
if 'com.android.permissioncontroller' not in f:raise SystemExit('permission prompt not foreground; no click')
img=call(['exec-out','screencap','-p']).stdout
if Image.open(io.BytesIO(img)).sizenot in ((2136,3200),(3200,2136)):raise SystemExit('unexpected size; no click')
path='/data/local/tmp/probe-c3-notification-inspect.xml'
try:
 call(['shell','uiautomator','dump',path])
 xml=call(['exec-out','cat',path]).stdout
finally:subprocess.run(base+['shell','rm','-f',path],capture_output=True)
root=E.fromstring(xml[xml.find(b'<?xml'):])
nodes=list(root.iter('node'))
messages=[n.attrib.get('text','') for n in nodes if n.attrib.get('resource-id')=='com.android.permissioncontroller:id/permission_message']
buttons=[n for n in nodes if n.attrib.get('resource-id')=='com.android.permissioncontroller:id/permission_allow_button' and n.attrib.get('text')=='允许' and n.attrib.get('clickable')=='true' and n.attrib.get('enabled')=='true']
if len(messages)!=1 or 'PiPocket' not in messages[0] or '通知' not in messages[0] or len(buttons)!=1:raise SystemExit('unexpected prompt; no click')
if 'com.android.permissioncontroller' not in focus():raise SystemExit('foreground changed; no click')
(out/'notification-before.png').write_bytes(img)
(out/'notification-before.xml').write_bytes(xml)
bounds=list(map(int,re.findall(r'\d+',buttons[0].attrib['bounds'])))
x=(bounds[0]+bounds[2])//2;y=(bounds[1]+bounds[3])//2
call(['shell','input','tap',str(x),str(y)])
(out/'notification-action.json').write_text(json.dumps({'focus':f.strip(),'message':messages[0],'action':'allow debug notification','coordinates':[x,y],'size':list(Image.open(io.BytesIO(img)).size)},ensure_ascii=False,indent=2),encoding='utf8')
print('handled debug app notification prompt')
