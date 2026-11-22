import subprocess,xml.etree.ElementTree as E
a=r'D:\Android\sdk\platform-tools\adb.exe'; base=[a,'-s','3B1647011PA00000']
def run(x):return subprocess.run(base+x,capture_output=True,text=True,encoding='utf8',errors='replace')
print(run(['shell','dumpsys','window']).stdout.split('mCurrentFocus=')[-1].splitlines()[0])
path='/data/local/tmp/probe-c3-install-inspect.xml'
try:
 r=run(['shell','uiautomator','dump',path]);print('dump exit',r.returncode)
 x=run(['exec-out','cat',path]).stdout
 root=E.fromstring(x[x.find('<?xml'):])
 for n in root.iter('node'):
  z=n.attrib
  if z.get('text') or z.get('content-desc'):print(z.get('package'),repr(z.get('text')),repr(z.get('content-desc')),z.get('clickable'),z.get('enabled'))
finally:run(['shell','rm','-f',path])
