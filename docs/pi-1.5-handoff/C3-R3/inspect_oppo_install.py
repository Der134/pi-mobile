import pathlib,subprocess,xml.etree.ElementTree as E,io,json
from PIL import Image
out=pathlib.Path(__file__).parent/'phone-c1-trace-error'
base=[r'D:\Android\sdk\platform-tools\adb.exe','-s','3B1647011PA00000']
def r(x):return subprocess.run(base+x,capture_output=True,timeout=45)
f=r(['shell','dumpsys','window']).stdout.decode('utf8','replace')
f=next((v for v in f.splitlines() if 'mCurrentFocus=' in v),'')
if 'com.oplus.appdetail' not in f:raise SystemExit('guide no longer in foreground')
img=r(['exec-out','screencap','-p']).stdout
size=Image.open(io.BytesIO(img)).size
if size not in ((1440,3168),(3168,1440)):raise SystemExit('unexpected screenshot')
tmp='/data/local/tmp/probe-c3-r3-oppo-guide.xml'
try:
 dump=r(['shell','uiautomator','dump',tmp]);xml=r(['exec-out','cat',tmp]).stdout
finally:r(['shell','rm','-f',tmp])
(out/'install-guide.png').write_bytes(img);(out/'install-guide.xml').write_bytes(xml)
root=E.fromstring(xml[xml.find(b'<?xml'):])
nodes=[]
for n in root.iter('node'):
 a=n.attrib
 if a.get('text') or a.get('content-desc'):nodes.append({k:a.get(k,'') for k in ('text','content-desc','clickable','enabled','bounds')})
data={'focus':f.strip(),'size':size,'dump_exit':dump.returncode,'nodes':nodes}
(out/'install-guide.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(data,ensure_ascii=False))
