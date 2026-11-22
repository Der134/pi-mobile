import pathlib,subprocess,xml.etree.ElementTree as E,io,json,time,datetime
from PIL import Image
root=pathlib.Path(__file__).parent
out=root/'tablet-install-observation';out.mkdir(exist_ok=False)
base=[r'D:\Android\sdk\platform-tools\adb.exe','-s','02888C1205441540']
def r(x):return subprocess.run(base+x,capture_output=True,timeout=40)
end=time.time()+80
while time.time()<end:
 focus=r(['shell','dumpsys','window']).stdout.decode('utf8','replace')
 focus=next((v for v in focus.splitlines() if 'mCurrentFocus=' in v),'')
 if 'com.miui.securitycenter' in focus and 'AdbInstallActivity' in focus:
  img=r(['exec-out','screencap','-p']).stdout
  size=Image.open(io.BytesIO(img)).size
  if size not in ((2136,3200),(3200,2136)):raise SystemExit('unexpected screenshot size')
  tmp='/data/local/tmp/probe-c3-tablet-installer-observe.xml'
  try:
   dump=r(['shell','uiautomator','dump',tmp])
   xml=r(['exec-out','cat',tmp]).stdout
  finally:r(['shell','rm','-f',tmp])
  (out/'installer.png').write_bytes(img);(out/'installer.xml').write_bytes(xml)
  rootxml=E.fromstring(xml[xml.find(b'<?xml'):])
  nodes=[]
  for n in rootxml.iter('node'):
   a=n.attrib
   if a.get('text') or a.get('content-desc'):nodes.append({k:a.get(k,'') for k in ('text','content-desc','resource-id','clickable','enabled','bounds')})
  data={'time':datetime.datetime.now(datetime.timezone.utc).isoformat(),'focus':focus.strip(),'size':size,'dump_exit':dump.returncode,'nodes':nodes}
  (out/'installer.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
  print(json.dumps(data,ensure_ascii=False),flush=True)
  break
 time.sleep(.5)
else:
 (out/'not-observed.txt').write_text('No AdbInstallActivity in 80 seconds',encoding='utf8')
 print('NOT OBSERVED')
