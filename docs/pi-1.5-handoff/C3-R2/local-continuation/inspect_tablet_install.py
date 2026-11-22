import pathlib,subprocess,xml.etree.ElementTree as E,io,json
from PIL import Image
out=pathlib.Path(__file__).parent/'tablet-case'
base=[r'D:\Android\sdk\platform-tools\adb.exe','-s','02888C1205441540']
def r(x):return subprocess.run(base+x,capture_output=True,timeout=45)
focus=r(['shell','dumpsys','window']).stdout.decode('utf8','replace')
focus=next((v for v in focus.splitlines() if 'mCurrentFocus=' in v),'')
if 'com.miui.securitycenter' not in focus:raise SystemExit('installer no longer in foreground')
img=r(['exec-out','screencap','-p']).stdout
size=Image.open(io.BytesIO(img)).size
if size not in ((2136,3200),(3200,2136)):raise SystemExit('unexpected screenshot size '+str(size))
tmp='/data/local/tmp/probe-c3-tablet-installer.xml'
try:
 dump=r(['shell','uiautomator','dump',tmp])
 xml=r(['exec-out','cat',tmp]).stdout
finally:r(['shell','rm','-f',tmp])
(out/'installer-live-screen.png').write_bytes(img);(out/'installer-live-ui.xml').write_bytes(xml)
root=E.fromstring(xml[xml.find(b'<?xml'):])
nodes=[]
for n in root.iter('node'):
 a=n.attrib
 if a.get('text') or a.get('content-desc'):nodes.append({k:a.get(k,'') for k in ('text','content-desc','resource-id','clickable','enabled','bounds')})
data={'focus':focus.strip(),'size':size,'dump_exit':dump.returncode,'nodes':nodes}
(out/'installer-live-ui.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(data,ensure_ascii=False))
