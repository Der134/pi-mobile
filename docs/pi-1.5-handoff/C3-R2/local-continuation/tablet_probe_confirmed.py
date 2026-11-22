import pathlib,subprocess,time,json,re,uuid,hashlib,struct,io,sys,traceback
from PIL import Image
OUT=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R2\local-continuation')
import tempfile
WORK=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-device-diagnostic-'))
APK=OUT/'pipocket-C3-local-debug.apk'
DEV=OUT/'tablet-case-confirmed'; DEV.mkdir(exist_ok=False)
ADB=r'D:\Android\sdk\platform-tools\adb.exe'; SERIAL='02888C1205441540'
PKG='com.pipocket.pipoc.debug'; NAME='probe-c3-'+uuid.uuid4().hex[:10]
expected='b74844f5d4a2ba1de71a0a8b32f329a592e087703f8e562d7af09101fc450dc2'
remote=[]; installed=False; origin=None; trace=[]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def call(args,required=True,timeout=90):
 args=[ADB,'-s',SERIAL,*map(str,args)]; start=time.time()
 p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout)
 trace.append({'args':args,'exit':p.returncode,'elapsed':round(time.time()-start,2)})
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
  if image.size not in [(2136,3200),(3200,2136)]:raise RuntimeError('permission screen dimensions')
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
 if (w,h) not in [(2136,3200),(3200,2136)]:raise RuntimeError('unexpected screenshot dimensions '+str((w,h)))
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
def main():
 global installed,origin
 if sha(APK)!=expected:raise RuntimeError('APK hash mismatch')
 origin=current()
 (DEV/'initial-focus.txt').write_text(origin,encoding='utf8')
 before=text(['shell','settings','get','secure','default_input_method']).strip()
 (DEV/'ime-before.txt').write_text(before,encoding='utf8')
 if package_path():raise RuntimeError('debug package already present; refuse overwrite')
 p=call(['install',str(APK)],required=False,timeout=180)
 (DEV/'install.txt').write_bytes(p.stdout+p.stderr)
 if p.returncode or b'Success' not in p.stdout:
  f=current();(DEV/'install-failure-focus.txt').write_text(f,encoding='utf8')
  if any(x in f.lower() for x in ('installer','security','permissioncontroller')):
   (DEV/'install-failure-screen.png').write_bytes(call(['exec-out','screencap','-p'],required=False).stdout)
   remote_path='/data/local/tmp/'+NAME+'-installer.xml'
   try:
    call(['shell','uiautomator','dump',remote_path],required=False,timeout=60)
    (DEV/'install-failure-ui.xml').write_bytes(call(['exec-out','cat',remote_path],required=False).stdout)
   finally:call(['shell','rm','-f',remote_path],required=False)
  raise RuntimeError('debug install failed; see install.txt and captured focus')
 installed=True
 path=package_path()
 if not path.startswith('package:'):raise RuntimeError('pm path missing')
 local=WORK/'phone-installed-base.apk'
 call(['pull',path.split(':',1)[1],str(local)],timeout=180)
 if sha(local)!=expected:raise RuntimeError('installed APK hash mismatch')
 (DEV/'installed-apk.json').write_text(json.dumps({'pm_path':path,'sha256':sha(local),'size':local.stat().st_size},indent=2),encoding='utf8')
 call(['shell','am','start','-n',PKG+'/com.pipocket.pipocket.MainActivity'])
 time.sleep(5);ui('launched')
 tap('引擎');tap('安装引擎资产');waitlabel('启动引擎',240)
 call(['shell','run-as',PKG,'mkdir','-p','files/pihome/extensions','files/pihome/agents','cache/probe-c3-subagents'])
 fixed=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3\fixed-npm.tgz')
 rp=remote_push(fixed)
 call(['shell','run-as',PKG,'tar','-xzf',rp,'-C','files/pihome'],timeout=180)
 fixture=OUT/'device-fixtures-followup'
 for src,dst in [('settings.json','files/pihome/settings.json'),('engine_args.json','files/engine_args.json'),('probe-c3-script.json','files/probe-c3-script.json'),('probe-faux.ts','files/pihome/extensions/probe-faux.ts'),('probe.md','files/pihome/agents/probe.md')]:
  stage(fixture/src,dst)
 nodepkg=ascat('files/pihome/npm/node_modules/pi-subagents/package.json')
 version=json.loads(nodepkg)['version']
 if version!='0.84.0':raise RuntimeError('wrong subagents version '+version)
 (DEV/'extension-version.json').write_text(json.dumps({'version':version,'npmArchiveSHA256':sha(fixed)},indent=2),encoding='utf8')
 tap('启动引擎');waitlabel('停止引擎',90)
 tap('聊天')
 started=time.time();ready=False
 while time.time()-started<90:
  nodes=ui('chat-ready-'+str(int(time.time()-started)))
  if any('w4faux' in n.attrib.get('content-desc','') for n in nodes):ready=True;break
  time.sleep(4)
 if not ready:raise RuntimeError('controlled provider not visible')
 tap('',cls='android.widget.EditText')
 guard();call(['shell','input','text','probe'])
 # iFlytek keeps Latin input in its composing bar until a delimiter commits it.
 # Verify focus/tree before sending a space; then verify actual EditText contents.
 nodes=ui('before-ime-commit')
 focused=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText' and n.attrib.get('focused')=='true']
 if len(focused)!=1:raise RuntimeError('composer not uniquely focused')
 guard();call(['shell','input','keyevent','62'])
 nodes=ui('after-ime-commit')
 edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText']
 if len(edits)!=1:raise RuntimeError('composer not unique after IME commit')
 committed=edits[0].attrib.get('text','').strip()
 # The controlled provider response is independent of prompt text. Accept only
 # the exact Latin probe or the observed iFlytek conversion; record what was sent.
 if committed not in ('probe','飘柔倍'):raise RuntimeError('unexpected committed test prompt '+repr(committed))
 (DEV/'committed-prompt.txt').write_text(committed,encoding='utf8')
 tap('发送')
 runbase='cache/probe-c3-subagents/async-subagent-runs'
 started=time.time();ids=[]
 while time.time()-started<120:
  listing=text(['shell','run-as',PKG,'ls','-1',runbase],required=False)
  ids=[x.strip() for x in listing.splitlines() if re.fullmatch('[0-9a-f-]{36}',x.strip())]
  if len(ids)>1:raise RuntimeError('unexpected repeated delegation '+repr(ids))
  if ids:
   st=ascat(runbase+'/'+ids[0]+'/status.json',required=False)
   try:status=json.loads(st)
   except Exception:status={}
   if status.get('state') not in [None,'queued','running']:break
  time.sleep(2)
 if len(ids)!=1:raise RuntimeError('no single run')
 rid=ids[0];(DEV/'status.json').write_text(st,encoding='utf8')
 if status.get('state')!='complete':raise RuntimeError('run did not complete: '+str(status.get('state')))
 output=ascat(runbase+'/'+rid+'/output-0.log')
 (DEV/'output-0.log').write_text(output,encoding='utf8')
 if 'W4-CHILD-OK' not in output:raise RuntimeError('missing child output')
 terminal=''
 for _ in range(20):
  terminal=ascat(runbase+'/'+rid+'/process-terminal.json',required=False)
  try:
   if json.loads(terminal).get('state')=='observed':break
  except Exception:pass
  time.sleep(1)
 (DEV/'process-terminal.json').write_text(terminal,encoding='utf8')
 processlog=ascat('files/probe-c3-faux-processes.jsonl',required=False)
 (DEV/'faux-processes.jsonl').write_text(processlog,encoding='utf8')
 entries=[json.loads(x) for x in processlog.splitlines() if x.strip()]
 (DEV/'summary.json').write_text(json.dumps({'runId':rid,'status':status.get('state'),'terminal':json.loads(terminal) if terminal.strip() else None,'providerProcesses':entries},ensure_ascii=False,indent=2),encoding='utf8')
 data=call(['exec-out','run-as',PKG,'tar','-cf','-','-C',runbase,rid],timeout=60).stdout
 (DEV/'run.tar').write_bytes(data)
 started=time.time();ack=False
 while time.time()-started<45:
  nodes=ui('complete-chat-'+str(int(time.time()-started)))
  vals=[n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in nodes]
  if any('No more faux responses queued' in v or '请求失败' in v for v in vals):
   raise RuntimeError('parent UI reports failed request')
  if any('background acknowledged' in v for v in vals):ack=True;break
  time.sleep(2)
 if not ack:raise RuntimeError('parent acknowledgement not observed')
 nodes=ui('complete-chat')
 team=[n for n in nodes if n.attrib.get('clickable')=='true' and n.attrib.get('content-desc','').startswith('团队')]
 if len(team)==1:
  label=team[0].attrib['content-desc'];tap(label);ui('complete-team')
 print('PHONE COMPLETE',rid,flush=True)
failed=False
try:
 main()
except Exception:
 failed=True
 # Collect only logs from this newly installed isolated debug app, never user auth.
 if installed:
  try:
   names=text(['shell','run-as',PKG,'ls','files/logs'],required=False).splitlines()
   for name in names:
    if re.fullmatch(r'engine-\d{4}-\d{2}-\d{2}\.log',name):
     raw=ascat('files/logs/'+name,required=False)
     (DEV/name).write_text(raw,encoding='utf8')
   raw=ascat('files/probe-c3-faux-processes.jsonl',required=False)
   (DEV/'faux-processes-on-failure.jsonl').write_text(raw,encoding='utf8')
   (DEV/'debug-pid-on-failure.txt').write_text(text(['shell','pidof',PKG],required=False),encoding='utf8')
  except Exception as collect_error:
   (DEV/'diagnostic-error.txt').write_text(repr(collect_error),encoding='utf8')
 (DEV/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
 print(traceback.format_exc(),flush=True)
finally:
 for p in remote:call(['shell','rm','-f',p],required=False)
 if installed:
  try:
   still=package_path()
   remotehash=text(['shell','sha256sum',still.split(':',1)[1]],required=False).split()[0] if still.startswith('package:') else ''
   if remotehash==expected:
    call(['shell','am','force-stop',PKG],required=False)
    call(['uninstall',PKG],required=False)
   else: (DEV/'cleanup-warning.txt').write_text('Debug APK identity changed; not uninstalled.',encoding='utf8')
  except Exception as e: (DEV/'cleanup-warning.txt').write_text(str(e),encoding='utf8')
 try:
  after=text(['shell','settings','get','secure','default_input_method'],required=False).strip()
  (DEV/'ime-after.txt').write_text(after,encoding='utf8')
  (DEV/'package-after.txt').write_text(package_path(),encoding='utf8')
 except Exception:pass
 (DEV/'temporary-path.txt').write_text(str(WORK),encoding='utf8')
 print('phone probe finished; inspect failure and cleanup evidence',flush=True)

if failed: sys.exit(1)
