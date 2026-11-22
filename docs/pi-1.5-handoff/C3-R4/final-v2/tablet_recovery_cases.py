import pathlib,subprocess,time,json,re,uuid,hashlib,struct,io,sys,traceback,datetime
from PIL import Image
OUT=pathlib.Path(__file__).resolve().parent
import tempfile
WORK=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-R4-device-'))
APK=OUT/'pipocket-C3-R4-v2-debug.apk'
DEV=OUT/'tablet-recovery-and-cases'; DEV.mkdir(exist_ok=False)
ADB=r'D:\Android\sdk\platform-tools\adb.exe'; SERIAL='02888C1205441540'
PKG='com.pipocket.pipoc.debug'; NAME='probe-c3r4-'+uuid.uuid4().hex[:10]
expected=json.loads((OUT/'apk-binding.json').read_text(encoding='utf8'))['sha256']
remote=[]; installed=False; origin=None; trace=[]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def call(args,required=True,timeout=90):
 args=[ADB,'-s',SERIAL,*map(str,args)]; start=time.time()
 p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
 trace.append({'at':datetime.datetime.now().astimezone().isoformat(),'args':args,'exit':p.returncode,'elapsed':round(time.time()-start,2)})
 (DEV/'commands.json').write_text(json.dumps(trace,ensure_ascii=False,indent=2),encoding='utf8')
 if required and p.returncode: raise RuntimeError('adb failed: '+repr(args)+' '+p.stderr.decode('utf8','replace')[:600])
 return p
def text(args,required=True,timeout=90):
 p=call(args,required,timeout)
 return p.stdout.decode('utf8','replace')
def current():
 raw=text(['shell','dumpsys','window'])
 lines=[x.strip() for x in raw.splitlines() if 'mCurrentFocus=' in x]
 if not lines:raise RuntimeError('no current focus')
 return lines[0]
def guard():
 f=current()
 if 'com.android.permissioncontroller' in f:
  data=call(['exec-out','screencap','-p']).stdout
  image=Image.open(io.BytesIO(data))
  if image.size not in [(3200,2136),(2136,3200)]:raise RuntimeError('permission screen dimensions')
  (DEV/'system-permission.png').write_bytes(data)
  rem='/data/local/tmp/'+NAME+'-permission.xml'
  try:
   call(['shell','uiautomator','dump',rem],timeout=60)
   raw=call(['exec-out','cat',rem]).stdout
  finally:call(['shell','rm','-f',rem],required=False)
  (DEV/'system-permission.xml').write_bytes(raw)
  print('WAITING_FOR_SYSTEM_PERMISSION',flush=True)
  start=time.time()
  while time.time()-start<300:
   time.sleep(2);f=current()
   if PKG in f:
    print('SYSTEM_PERMISSION_DISMISSED',flush=True)
    return f
   if 'com.android.permissioncontroller' not in f:raise RuntimeError('unexpected foreground while waiting: '+f)
  raise RuntimeError('system permission remained pending after 300 seconds')
 if PKG not in f:raise RuntimeError('foreground is not debug app: '+f)
 return f
def snap(tag):
 focus=guard()
 data=call(['exec-out','screencap','-p']).stdout
 if not data.startswith(b'\x89PNG\r\n\x1a\n'):raise RuntimeError('bad screenshot')
 image=Image.open(io.BytesIO(data)); w,h=image.size
 if (w,h) not in [(3200,2136),(2136,3200)]:raise RuntimeError('unexpected screenshot dimensions '+str((w,h)))
 small=image.convert('RGB').resize((144,316))
 pixels=list(small.getdata()); nonwhite=sum(1 for x in pixels if min(x)<245)/len(pixels)
 (DEV/(tag+'.png')).write_bytes(data)
 (DEV/(tag+'-screen.json')).write_text(json.dumps({'focus':focus,'width':w,'height':h,'nonwhite':nonwhite},ensure_ascii=False,indent=2),encoding='utf8')
 if nonwhite<0.01:raise RuntimeError('screenshot nearly blank')
 return w,h
def ui(tag):
 dims=snap(tag)
 remote_path='/data/local/tmp/'+NAME+'-ui.xml'
 try:
  call(['shell','uiautomator','dump',remote_path],timeout=60)
  raw=call(['exec-out','cat',remote_path]).stdout
 finally:
  call(['shell','rm','-f',remote_path],required=False)
 import xml.etree.ElementTree as ET
 xml=raw[raw.find(b'<?xml'):] if b'<?xml' in raw else raw[raw.find(b'<hierarchy'):]
 if not xml:raise RuntimeError('no UI hierarchy')
 (DEV/(tag+'.xml')).write_bytes(xml)
 tree=ET.fromstring(xml)
 nodes=list(tree.iter('node'))
 if not any(n.attrib.get('package')==PKG for n in nodes):raise RuntimeError('tree not target app')
 root=nodes[0].attrib.get('bounds','')
 if root not in ('[0,0][%d,%d]'%dims,):raise RuntimeError('tree/screenshot size mismatch '+root)
 return nodes
seq=0
def tap(label,cls=None):
 global seq
 seq+=1; nodes=ui('tap-%02d'%seq)
 matches=[n for n in nodes if n.attrib.get('clickable')=='true' and n.attrib.get('enabled')=='true' and ((cls and n.attrib.get('class')==cls) or (not cls and n.attrib.get('content-desc')==label))]
 if len(matches)!=1:raise RuntimeError('tap target not unique '+str((label,cls,len(matches))))
 nums=list(map(int,re.findall(r'\d+',matches[0].attrib['bounds'])))
 x=(nums[0]+nums[2])//2;y=(nums[1]+nums[3])//2
 guard();call(['shell','input','tap',x,y]);time.sleep(1)
def waitlabel(label,seconds=180):
 start=time.time();i=0
 while time.time()-start<seconds:
  nodes=ui('wait-'+label[:3]+'-'+str(i));i+=1
  if any(n.attrib.get('content-desc')=='是我放的，继续' and n.attrib.get('clickable')=='true' for n in nodes):
   tap('是我放的，继续')
   continue
  if any(n.attrib.get('content-desc')==label and n.attrib.get('enabled')=='true' for n in nodes):return
  time.sleep(5)
 raise RuntimeError('UI wait timeout '+label)
def remote_push(local):
 dest='/data/local/tmp/'+NAME+'-'+local.name
 remote.append(dest);call(['push',str(local),dest],timeout=180)
 return dest
def stage(src,dst):
 r=remote_push(src);call(['shell','run-as',PKG,'cp',r,dst])
def package_path():
 return text(['shell','pm','path',PKG],required=False).strip()
def ascat(path,required=True):
 return text(['exec-out','run-as',PKG,'cat',path],required=required)

def tap_contains(fragment,tag):
 nodes=ui(tag)
 matches=[n for n in nodes if n.attrib.get('clickable')=='true' and n.attrib.get('enabled')=='true' and fragment in (n.attrib.get('content-desc','')+' '+n.attrib.get('text',''))]
 if len(matches)!=1:raise RuntimeError('target not unique '+fragment+' '+str(len(matches)))
 nums=list(map(int,re.findall(r'\d+',matches[0].attrib['bounds'])))
 guard();call(['shell','input','tap',(nums[0]+nums[2])//2,(nums[1]+nums[3])//2]);time.sleep(1)

def swipe_scroll(direction, tag):
 nodes=ui(tag)
 matches=[n for n in nodes if n.attrib.get('scrollable')=='true' and n.attrib.get('enabled')=='true']
 if len(matches)!=1: raise RuntimeError('scroll view not unique '+str(len(matches)))
 nums=list(map(int,re.findall(r'\d+',matches[0].attrib['bounds'])))
 x=(nums[0]+nums[2])//2; top=nums[1]+(nums[3]-nums[1])//4; bottom=nums[3]-(nums[3]-nums[1])//4
 guard(); call(['shell','input','swipe',x,bottom if direction=='down' else top,x,top if direction=='down' else bottom,'450']); time.sleep(.5)

def tap_text(label):
 nodes=ui('semantic-'+str(uuid.uuid4())[:6])
 matches=[n for n in nodes if n.attrib.get('clickable')=='true' and n.attrib.get('enabled')=='true' and (n.attrib.get('content-desc')==label or n.attrib.get('text')==label)]
 if len(matches)!=1: raise RuntimeError('semantic control unavailable '+label+' '+str(len(matches)))
 nums=list(map(int,re.findall(r'\d+',matches[0].attrib['bounds'])))
 guard();call(['shell','input','tap',(nums[0]+nums[2])//2,(nums[1]+nums[3])//2]);time.sleep(1)

def process_snapshot(tag):
 guard()
 uid=text(['shell','run-as',PKG,'id','-u'],required=False).strip()
 ps=text(['shell','ps','-A','-n','-o','UID,PID,PPID,PGID,NAME,ARGS'],required=False)
 try: label='u0_a'+str(int(uid)-10000)
 except ValueError: label=''
 rows=[line for line in ps.splitlines() if line.split() and line.split()[0] in (uid,label)]
 (DEV/(tag+'-processes.json')).write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'uid':uid,'rows':rows},ensure_ascii=False,indent=2),encoding='utf8')
 if not uid or not rows: raise RuntimeError('process snapshot unavailable '+tag)

def navigate_engine():
 nodes=ui('before-engine-navigation')
 if not any(n.attrib.get('content-desc')=='引擎' and n.attrib.get('clickable')=='true' for n in nodes):
  print('WAITING_FOR_KEYBOARD_DISMISS',flush=True)
  start=time.time();i=0
  while time.time()-start<300:
   nodes=ui('keyboard-wait-'+str(i));i+=1
   if any(n.attrib.get('content-desc')=='引擎' and n.attrib.get('clickable')=='true' for n in nodes):break
   time.sleep(3)
  else:raise RuntimeError('engine navigation remained unavailable; current UI retained')
 tap('引擎')

def disable_setting(fragment):
 for i in range(20):
  tag='scroll-'+fragment+'-'+str(i)
  nodes=ui(tag)
  switches=[n for n in nodes if n.attrib.get('class')=='android.widget.Switch' and fragment in n.attrib.get('content-desc','')]
  (DEV/(tag+'-all-switches.json')).write_text(json.dumps([n.attrib for n in nodes if n.attrib.get('class')=='android.widget.Switch'],ensure_ascii=False,indent=2),encoding='utf8')
  if len(switches)==1:
   switch=switches[0];state=switch.attrib.get('checked')
   if state not in ('true','false'):raise RuntimeError('unknown switch state '+fragment)
   if state=='true':
    # Another complete dump immediately before the click.
    nodes=ui(tag+'-before-click')
    switches=[n for n in nodes if n.attrib.get('class')=='android.widget.Switch' and fragment in n.attrib.get('content-desc','') and n.attrib.get('clickable')=='true']
    if len(switches)!=1 or switches[0].attrib.get('checked')!='true':raise RuntimeError('switch changed')
    nums=list(map(int,re.findall(r'\d+',switches[0].attrib['bounds'])))
    guard();call(['shell','input','tap',(nums[0]+nums[2])//2,(nums[1]+nums[3])//2]);time.sleep(1)
   nodes=ui(tag+'-after')
   matches=[n for n in nodes if n.attrib.get('class')=='android.widget.Switch' and fragment in n.attrib.get('content-desc','')]
   if len(matches)!=1 or matches[0].attrib.get('checked')!='false':raise RuntimeError('switch did not turn off '+fragment)
   return
  if len(switches)>1:raise RuntimeError('ambiguous switch '+fragment)
  swipe_scroll('down',tag+'-scroll')
 raise RuntimeError('switch not found by scrolling '+fragment)

def main():
 global installed,origin,server,reverse_set,original_ime,ime_changed
 import os,socket,shutil
 if sha(APK)!=expected:raise RuntimeError('APK mismatch')
 if package_path():raise RuntimeError('existing debug package; no overwrite')
 origin=current();(DEV/'initial-focus.txt').write_text(origin,encoding='utf8')
 if 'com.pipocket.pipoc/' not in origin: raise RuntimeError('initial foreground gate failed '+origin)
 data=call(['exec-out','screencap','-p']).stdout
 if Image.open(io.BytesIO(data)).size not in [(3200,2136),(2136,3200)]:raise RuntimeError('initial screen dimensions')
 original_ime=text(['shell','settings','get','secure','default_input_method']).strip()
 (DEV/'ime-before.txt').write_text(original_ime,encoding='utf8')
 if 'tcp:18765' in text(['reverse','--list'],required=False):raise RuntimeError('port reverse already owned')
 probe=socket.socket();probe.bind(('127.0.0.1',18765));probe.close()
 node=shutil.which('node')
 if not node:raise RuntimeError('node unavailable')
 env=dict(os.environ,C1_R2_LOG=str(DEV/'server'))
 serverlog=(DEV/'server.stdout').open('wb');servererr=(DEV/'server.stderr').open('wb')
 server=subprocess.Popen([node,str(OUT.parent/'final/device-fixture/faux-server.mjs')],cwd=DEV,env=env,stdout=serverlog,stderr=servererr)
 for _ in range(50):
  if server.poll() is not None:raise RuntimeError('fake server terminated')
  try:
   with socket.create_connection(('127.0.0.1',18765),timeout=.2):break
  except OSError:time.sleep(.2)
 else:raise RuntimeError('fake server not listening')
 call(['reverse','tcp:18765','tcp:18765']);reverse_set=True
 p=call(['install',str(APK)],required=False,timeout=180)
 (DEV/'install.txt').write_bytes(p.stdout+p.stderr)
 if p.returncode or b'Success' not in p.stdout:
  focus=current();(DEV/'install-failure-focus.txt').write_text(focus,encoding='utf8')
  if any(x in focus for x in ('packageinstaller','permissioncontroller','securitycenter')):
   data=call(['exec-out','screencap','-p']).stdout
   if Image.open(io.BytesIO(data)).size not in [(3200,2136),(2136,3200)]:raise RuntimeError('install screen dimensions')
   (DEV/'install-failure.png').write_bytes(data)
   rem='/data/local/tmp/'+NAME+'-install.xml'
   try:
    call(['shell','uiautomator','dump',rem],timeout=60)
    (DEV/'install-failure.xml').write_bytes(call(['exec-out','cat',rem]).stdout)
   finally:call(['shell','rm','-f',rem],required=False)
  raise RuntimeError('debug install failed')
 installed=True
 path=package_path()
 local=WORK/'installed-base.apk';call(['pull',path.split(':',1)[1],str(local)],timeout=180)
 if sha(local)!=expected:raise RuntimeError('installed APK mismatch')
 (DEV/'installed-apk.json').write_text(json.dumps({'pm_path':path,'sha256':sha(local)},indent=2),encoding='utf8')
 if original_ime!='com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME':
  call(['shell','ime','set','com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME']);ime_changed=True
  if text(['shell','settings','get','secure','default_input_method']).strip()!='com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME':raise RuntimeError('temporary IME selection not applied')
 call(['shell','am','start','-n',PKG+'/com.pipocket.pipocket.MainActivity'])
 time.sleep(5);ui('launched')
 nodes=ui('engine-initial')
 if not any(n.attrib.get('content-desc')=='安装引擎资产' and n.attrib.get('clickable')=='true' for n in nodes):tap('引擎')
 tap('安装引擎资产');waitlabel('启动引擎',240)
 call(['shell','run-as',PKG,'mkdir','-p','files/pihome/extensions'])
 stage(pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R3\c1-device-fixture-slow\probe-c1-r2.ts'),'files/pihome/extensions/probe-c1-r2.ts')
 stage(pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R3\c1-device-fixture-slow\image.png'),'files/probe-c1-r2-image.png')
 tap('启动引擎');waitlabel('停止引擎',120)
 # UI path exercises SettingsManager rather than writing configuration files.
 tap('设置')
 disable_setting('自动压缩');disable_setting('自动重试')
 settings=json.loads(ascat('files/pihome/settings.json'))
 evidence={'compactionEnabled':(settings.get('compaction') or {}).get('enabled'),'retryEnabled':(settings.get('retry') or {}).get('enabled')}
 (DEV/'settings-state.json').write_text(json.dumps(evidence,indent=2),encoding='utf8')
 if evidence!={'compactionEnabled':False,'retryEnabled':False}:raise RuntimeError('settings did not persist both false')
 tap('聊天')
 nodes=ui('model-initial')
 labels=[n.attrib.get('content-desc','') for n in nodes]
 if not any('probe-c1-r2' in x for x in labels):
  choices=[n.attrib.get('content-desc','') for n in nodes if n.attrib.get('class')=='android.widget.Button' and n.attrib.get('content-desc') in ('未配置模型','…')]
  if len(choices)!=1:raise RuntimeError('model chip not uniquely identifiable')
  tap(choices[0]);tap_contains('probe-c1-r2/c1-r2','choose-model')
  nodes=ui('model-selected')
 if not any('probe-c1-r2' in n.attrib.get('content-desc','') for n in nodes):raise RuntimeError('faux provider not selected')
 def send_probe(mode):
  ime=text(['shell','settings','get','secure','default_input_method']).strip()
  if ime!='com.google.android.inputmethod.latin/com.android.inputmethod.latin.LatinIME':raise RuntimeError('Gboard not active')
  tap('',cls='android.widget.EditText')
  for keys in [['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_C'],['keyevent','KEYCODE_1'],
['keycombination','KEYCODE_SHIFT_LEFT','KEYCODE_R'],
      ['keyevent','KEYCODE_2','KEYCODE_SPACE'],['keyevent']+['KEYCODE_'+c.upper() for c in mode]+['KEYCODE_SPACE']]:
   guard();call(['shell','input',*keys])
  nodes=ui('typed-'+mode)
  edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText' and n.attrib.get('focused')=='true']
  if len(edits)!=1:raise RuntimeError('composer focus missing')
  entered=edits[0].attrib.get('text','')
  if entered=='C1R2 '+mode.capitalize()+' ':
   for keys in [['keyevent','KEYCODE_MOVE_END'],['keyevent']+['KEYCODE_DPAD_LEFT']*len(mode),['keyevent','KEYCODE_DEL'],['keyevent','KEYCODE_'+mode[0].upper()]]:
    guard();call(['shell','input',*keys])
   nodes=ui('corrected-'+mode)
   edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText']
   if len(edits)!=1:raise RuntimeError('composer not unique')
   entered=edits[0].attrib.get('text','')
  (DEV/('prompt-'+mode+'.txt')).write_text(entered,encoding='utf8')
  if entered.strip()!='C1R2 '+mode:raise RuntimeError('exact prompt not present, no send')
  tap('发送')
 send_probe('abort')
 start=time.time();partial=False;i=0
 while time.time()-start<90:
  nodes=ui('await-partial-'+str(i));i+=1
  vals=[n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in nodes]
  if any('partial-' in v for v in vals):partial=True;break
  time.sleep(.5)
 if not partial:raise RuntimeError('no partial visible; abort not sent')
 nodes=ui('before-abort')
 if not any('partial-' in n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in nodes):raise RuntimeError('partial disappeared before abort')
 tap('停止生成')
 start=time.time();settled=False;i=0
 while time.time()-start<45:
  nodes=ui('abort-settle-'+str(i));i+=1
  if not any(n.attrib.get('content-desc')=='停止生成' and n.attrib.get('enabled')=='true' for n in nodes):settled=True;break
  time.sleep(1)
 if not settled:raise RuntimeError('abort did not settle')
 for i in range(4):
  ui('abort-review-'+str(i))
  swipe_scroll('up','abort-scroll-'+str(i))
 navigate_engine();process_snapshot('before-engine-stop');tap('停止引擎');waitlabel('启动引擎',120);process_snapshot('after-engine-stop')
 tap('聊天');ui('chat-after-engine-stop')
 tap('引擎');tap('启动引擎');waitlabel('停止引擎',120);process_snapshot('after-engine-restart')
 tap('聊天');ui('chat-after-restart')
 send_probe('success')
 start=time.time();found=False;i=0
 while time.time()-start<90:
  nodes=ui('recovery-response-'+str(i));i+=1
  vals=[n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in nodes]
  if any('请求失败' in v for v in vals):raise RuntimeError('recovery request failed')
  if any('C1 final success' in v for v in vals):found=True;break
  time.sleep(.5)
 if not found:raise RuntimeError('recovery final missing')
 for mode in ('error','large','interrupt'):
  request_path=DEV/'server/requests.jsonl'
  count_before=len(request_path.read_text(encoding='utf8').splitlines()) if request_path.exists() else 0
  send_probe(mode)
  start=time.time();found=False;seen_running=False;i=0;new_requests=[]
  while time.time()-start<180:
   nodes=ui(mode+'-result-'+str(i));i+=1
   vals=[n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in nodes]
   running=any(n.attrib.get('content-desc')=='停止生成' and n.attrib.get('enabled')=='true' for n in nodes)
   seen_running=seen_running or running
   requests=request_path.read_text(encoding='utf8').splitlines() if request_path.exists() else []
   new_requests=[json.loads(x) for x in requests[count_before:]]
   if mode=='interrupt':found=bool(new_requests) and not running and any('malformed server-sent event JSON' in v for v in vals)
   else:found=any('C1 final '+mode in v for v in vals) and any(x.get('mode')==mode and x.get('followup') for x in new_requests)
   if found:break
   time.sleep(1)
  (DEV/(mode+'-observation.json')).write_text(json.dumps({'found':found,'seenRunning':seen_running,'requestsBefore':count_before,'newRequests':len(new_requests),'elapsedSeconds':round(time.time()-start,2)},indent=2),encoding='utf8')
  if not found:raise RuntimeError('case not confirmed '+mode)
  process_snapshot(mode+'-processes')
  (DEV/(mode+'-meminfo.txt')).write_text(text(['shell','dumpsys','meminfo',PKG],required=False),encoding='utf8')
  (DEV/(mode+'-system-meminfo.txt')).write_text(text(['shell','cat','/proc/meminfo'],required=False),encoding='utf8')
  for i in range(6):ui(mode+'-review-'+str(i));swipe_scroll('up',mode+'-scroll-'+str(i))
 paths=text(['shell','run-as',PKG,'find','files/pihome/sessions','-type','f','-name','*.jsonl'],required=False).splitlines()
 paths=[p.strip() for p in paths if p.startswith('files/pihome/sessions/') and p.endswith('.jsonl') and '..' not in p]
 (DEV/'session-paths.json').write_text(json.dumps(paths,indent=2),encoding='utf8')
 for i,p in enumerate(paths):(DEV/('session-'+str(i)+'.jsonl')).write_text(ascat(p,required=False),encoding='utf8')
 (DEV/'abort-recovery.json').write_text(json.dumps({'partialObserved':partial,'abortSettled':settled,'normalStopRestart':True,'recoveryFinal':found,'apk':expected},indent=2),encoding='utf8')
 print('ABORT, NORMAL STOP/RESTART, RECOVERY: UI observed; inspect raw trace',flush=True)

failed=False;server=None;reverse_set=False;original_ime=None;ime_changed=False
try:main()
except Exception:
 failed=True;(DEV/'failure.txt').write_text(traceback.format_exc(),encoding='utf8');print(traceback.format_exc(),flush=True)
finally:
 if installed:
  try:
   for n in text(['shell','run-as',PKG,'ls','files/logs'],required=False).splitlines():
    if re.fullmatch(r'engine-\d{4}-\d{2}-\d{2}\.log',n):(DEV/n).write_text(ascat('files/logs/'+n,required=False),encoding='utf8')
  except Exception as e:(DEV/'diagnostic-error.txt').write_text(repr(e),encoding='utf8')
 if installed:
  cleanup=[]
  for probe in ['files/pihome/extensions/probe-c1-r2.ts','files/probe-c1-r2-image.png']:
   existed=call(['shell','run-as',PKG,'test','-e',probe],required=False).returncode==0
   if existed: call(['shell','run-as',PKG,'rm',probe],required=False)
   remaining=call(['shell','run-as',PKG,'test','-e',probe],required=False).returncode==0
   cleanup.append({'path':probe,'existed':existed,'remaining':remaining})
  (DEV/'probe-cleanup.json').write_text(json.dumps(cleanup,indent=2),encoding='utf8')
 for p in remote:call(['shell','rm','-f',p],required=False)
 if installed:
  try:
   p=package_path()
   remotehash=text(['shell','sha256sum',p.split(':',1)[1]],required=False).split()[0] if p.startswith('package:') else ''
   if remotehash==expected:
    call(['shell','am','force-stop',PKG],required=False);call(['uninstall',PKG],required=False)
   else:(DEV/'cleanup-warning.txt').write_text('APK identity changed; not uninstalled',encoding='utf8')
  except Exception as e:(DEV/'cleanup-warning.txt').write_text(repr(e),encoding='utf8')
 if reverse_set:call(['reverse','--remove','tcp:18765'],required=False)
 if server:
  server.terminate()
  try:server.wait(timeout=10)
  except Exception:server.kill();server.wait(timeout=10)
 if ime_changed and original_ime:
  call(['shell','ime','set',original_ime],required=False)
 try:
  (DEV/'ime-after.txt').write_text(text(['shell','settings','get','secure','default_input_method'],required=False).strip(),encoding='utf8')
  (DEV/'package-after.txt').write_text(package_path(),encoding='utf8')
  (DEV/'reverse-after.txt').write_text(text(['reverse','--list'],required=False),encoding='utf8')
 except Exception:pass
 (DEV/'temporary-path.txt').write_text(str(WORK),encoding='utf8')
 print('device test finished; inspect exact evidence',flush=True)
if failed:sys.exit(1)
