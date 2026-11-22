from pathlib import Path
import hashlib,json,re,struct,subprocess,sys,time,xml.etree.ElementTree as ET

HERE=Path(__file__).resolve().parent
ADB='D:/Android/sdk/platform-tools/adb.exe'
SERIAL='02888C1205441540'
PKG='com.pipocket.probe1b'
FORMAL='com.pipocket.pipoc'
def adb(*args,binary=False,check=True):
 p=subprocess.run([ADB,'-s',SERIAL,*args],capture_output=True,check=False,timeout=45)
 if check and p.returncode:
  log('adb-error',action=args[0],stdout=p.stdout.decode('utf-8',errors='replace'),stderr=p.stderr.decode('utf-8',errors='replace'))
  raise RuntimeError('adb command failed')
 return p.stdout if binary else p.stdout.decode('utf-8',errors='replace').strip()
def log(event,**data):
 row={'time':time.strftime('%Y-%m-%dT%H:%M:%S'),'event':event,**data}
 with (HERE/'device-actions.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 print(json.dumps(row,ensure_ascii=False),flush=True)
def focus(allowed=(PKG,)):
 state=adb('shell','dumpsys','window')
 m=re.search(r'mCurrentFocus=([^\r\n]+)',state)
 value=m.group(1) if m else 'UNKNOWN'
 log('focus',value=value)
 if not any(p+'/' in value for p in allowed):raise RuntimeError('FRONT APP SAFETY GATE: '+value)
 return value
def screenshot(name):
 focus()
 data=adb('exec-out','screencap','-p',binary=True)
 assert data[:8]==b'\x89PNG\r\n\x1a\n'
 width,height=struct.unpack('>II',data[16:24]);assert width>0 and height>0
 (HERE/f'{name}.png').write_bytes(data)
 log('screen',name=name,width=width,height=height,sha256=hashlib.sha256(data).hexdigest())
 return width,height
def tap(label,step):
 focus();screenshot(step+'-before')
 adb('shell','uiautomator','dump','/data/local/tmp/probe1b-window.xml')
 xml=adb('shell','cat','/data/local/tmp/probe1b-window.xml')
 (HERE/f'{step}.xml').write_text(xml,encoding='utf-8')
 tree=ET.fromstring(xml);parents={c:p for p in tree.iter() for c in p}
 nodes=[n for n in tree.iter('node') if n.get('text')==label or n.get('content-desc')==label]
 if len(nodes)!=1:raise RuntimeError(f'button {label}: {len(nodes)} matches')
 n=nodes[0]
 while n.get('clickable')!='true' and n in parents:n=parents[n]
 if n.get('enabled')!='true' or n.get('clickable')!='true':raise RuntimeError('button disabled')
 x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds','')))
 focus();adb('shell','input','tap',str((x1+x2)//2),str((y1+y2)//2))
 log('tap',label=label,bounds=[x1,y1,x2,y2],enabled=True)
def audit():
 text=adb('exec-out','run-as',PKG,'cat','files/device-audit.jsonl')
 return [json.loads(s) for s in text.splitlines() if s.startswith('{')]
def wait_event(event,timeout=55):
 end=time.monotonic()+timeout
 while time.monotonic()<end:
  focus()
  rows=audit()
  found=[r for r in rows if r['event']==event]
  if found:return found[-1]
  time.sleep(1)
 raise RuntimeError('missing event '+event)
def collect():
 for name in ['device-audit.jsonl','child-trace.jsonl']:
  (HERE/name).write_bytes(adb('exec-out','run-as',PKG,'cat','files/'+name,binary=True))

mode=sys.argv[1]
if mode=='install':
 focus((FORMAL,PKG))
 apk=HERE/'pipocket-probe1b-debug.apk'
 proof=json.loads((HERE/'apk-verification.json').read_text())
 assert hashlib.sha256(apk.read_bytes()).hexdigest()==proof['sha256']
 assert proof['package']==PKG and proof['internet_permission'] is False
 log('install',output=adb('install',str(apk)))
 adb('shell','pm','grant',PKG,'android.permission.POST_NOTIFICATIONS')
 focus((FORMAL,PKG))
 log('launch',output=adb('shell','am','start','-n',PKG+'/com.pipocket.pipocket.MainActivity'))
 time.sleep(2);focus();screenshot('ready')
elif mode=='suite':
 tap('RUN SUITE','suite')
 done=wait_event('suite-done');collect();screenshot('suite-result');log('suite-result',result=done)
 assert done['passed']==done['total'] and done['modelCalls']==0
elif mode=='collect-suite':
 done=wait_event('suite-done');collect();screenshot('suite-result');log('suite-result',result=done)
 assert done['passed']==8 and done['total']==8 and done['modelCalls']==0
 services=adb('shell','dumpsys','activity','services',PKG)
 (HERE/'suite-services.txt').write_text(services,encoding='utf-8')
 assert 'isForeground=true' not in services
elif mode=='inspect-start':
 tap('START FGS INSPECTION','fgs-start')
 ready=wait_event('inspection-ready');collect();screenshot('fgs-running')
 services=adb('shell','dumpsys','activity','services',PKG)
 (HERE/'fgs-running.txt').write_text(services,encoding='utf-8')
 assert 'isForeground=true' in services
 log('fgs-confirmed',pid=ready['pid'],marker=adb('exec-out','run-as',PKG,'cat','files/engine_active'))
elif mode=='inspect-stop':
 tap('STOP INSPECTION','fgs-stop');wait_event('inspection-stopped');collect();screenshot('fgs-stopped')
 services=adb('shell','dumpsys','activity','services',PKG)
 (HERE/'fgs-stopped.txt').write_text(services,encoding='utf-8')
 assert 'isForeground=true' not in services
 log('fgs-stopped')
elif mode=='remove':
 focus();collect()
 log('uninstall',output=adb('uninstall',PKG))
 adb('shell','rm','-f','/data/local/tmp/probe1b-window.xml')
 packages=adb('shell','pm','list','packages',PKG)
 assert PKG not in packages
 log('cleanup',probe_installed=False)
else:raise ValueError(mode)
