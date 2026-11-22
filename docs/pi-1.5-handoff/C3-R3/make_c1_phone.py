import pathlib
out=pathlib.Path(__file__).parent;old=out.parent/'C3-R2/local-continuation/phone_probe_trust_fixed.py'
s=old.read_text(encoding='utf8').split('def main():')[0]
s=s.replace("OUT=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R2\local-continuation')","OUT=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R3')")
s=s.replace("APK=OUT/'pipocket-C3-local-debug.apk'","APK=OUT/'pipocket-C3-R3-debug.apk'")
s=s.replace("DEV=OUT/'phone-case-trust-fixed'; DEV.mkdir(exist_ok=False)","DEV=OUT/'phone-c1-success'; DEV.mkdir(exist_ok=False)")
s=s.replace("expected='b74844f5d4a2ba1de71a0a8b32f329a592e087703f8e562d7af09101fc450dc2'","expected=json.loads((OUT/'apk-binding.json').read_text(encoding='utf8'))['sha256']")
s=s.replace("prefix='pipocket-C3-device-diagnostic-'","prefix='pipocket-C3-R3-device-'")
tail = r'''
def tap_contains(fragment,tag):
 nodes=ui(tag)
 matches=[n for n in nodes if n.attrib.get('clickable')=='true' and n.attrib.get('enabled')=='true' and fragment in (n.attrib.get('content-desc','')+' '+n.attrib.get('text',''))]
 if len(matches)!=1:raise RuntimeError('target not unique '+fragment+' '+str(len(matches)))
 nums=list(map(int,re.findall(r'\d+',matches[0].attrib['bounds'])))
 guard();call(['shell','input','tap',(nums[0]+nums[2])//2,(nums[1]+nums[3])//2]);time.sleep(1)

def disable_setting(fragment):
 # Fresh screenshot and hierarchy immediately before any switch click.
 global seq
 seq+=1; tag='setting-'+str(seq);ui(tag)
 import xml.etree.ElementTree as ET
 root=ET.parse(DEV/(tag+'.xml')).getroot()
 parent={c:p for p in root.iter() for c in p}
 labels=[n for n in root.iter('node') if fragment in (n.attrib.get('text','')+' '+n.attrib.get('content-desc',''))]
 if len(labels)!=1:raise RuntimeError('setting label not unique '+fragment)
 node=labels[0];switch=None
 while node in parent:
  node=parent[node]
  switches=[n for n in node.iter('node') if n.attrib.get('class')=='android.widget.Switch']
  if len(switches)==1:switch=switches[0];break
  if len(switches)>1:break
 if switch is None:raise RuntimeError('cannot associate switch '+fragment)
 state=switch.attrib.get('checked')
 if state not in ('true','false'):raise RuntimeError('switch state unknown')
 if state=='true':
  nums=list(map(int,re.findall(r'\d+',switch.attrib['bounds'])))
  guard();call(['shell','input','tap',(nums[0]+nums[2])//2,(nums[1]+nums[3])//2]);time.sleep(1)
  nodes=ui(tag+'-after')
  # Persistent settings are re-read below, after both switches.
  if not nodes:raise RuntimeError('empty post-click tree')

def main():
 global installed,origin,server,reverse_set
 import os,socket,shutil
 if sha(APK)!=expected:raise RuntimeError('APK mismatch')
 if package_path():raise RuntimeError('existing debug package; no overwrite')
 origin=current();(DEV/'initial-focus.txt').write_text(origin,encoding='utf8')
 (DEV/'ime-before.txt').write_text(text(['shell','settings','get','secure','default_input_method']).strip(),encoding='utf8')
 if 'tcp:18765' in text(['reverse','--list'],required=False):raise RuntimeError('port reverse already owned')
 probe=socket.socket();probe.bind(('127.0.0.1',18765));probe.close()
 node=shutil.which('node')
 if not node:raise RuntimeError('node unavailable')
 env=dict(os.environ,C1_R2_LOG=str(DEV/'server'))
 serverlog=(DEV/'server.stdout').open('wb');servererr=(DEV/'server.stderr').open('wb')
 server=subprocess.Popen([node,str(OUT/'c1-device-fixture/faux-server.mjs')],cwd=DEV,env=env,stdout=serverlog,stderr=servererr)
 for _ in range(50):
  if server.poll() is not None:raise RuntimeError('fake server terminated')
  try:
   with socket.create_connection(('127.0.0.1',18765),timeout=.2):break
  except OSError:time.sleep(.2)
 else:raise RuntimeError('fake server not listening')
 call(['reverse','tcp:18765','tcp:18765']);reverse_set=True
 p=call(['install',str(APK)],required=False,timeout=180)
 (DEV/'install.txt').write_bytes(p.stdout+p.stderr)
 if p.returncode or b'Success' not in p.stdout:raise RuntimeError('debug install failed')
 installed=True
 path=package_path()
 local=WORK/'installed-base.apk';call(['pull',path.split(':',1)[1],str(local)],timeout=180)
 if sha(local)!=expected:raise RuntimeError('installed APK mismatch')
 (DEV/'installed-apk.json').write_text(json.dumps({'pm_path':path,'sha256':sha(local)},indent=2),encoding='utf8')
 call(['shell','am','start','-n',PKG+'/com.pipocket.pipocket.MainActivity'])
 time.sleep(5);ui('launched')
 tap('引擎');tap('安装引擎资产');waitlabel('启动引擎',240)
 call(['shell','run-as',PKG,'mkdir','-p','files/pihome/extensions'])
 stage(OUT/'c1-device-fixture/probe-c1-r2.ts','files/pihome/extensions/probe-c1-r2.ts')
 stage(OUT/'c1-device-fixture/image.png','files/probe-c1-r2-image.png')
 tap('启动引擎');waitlabel('停止引擎',120)
 # UI path exercises SettingsManager rather than writing configuration files.
 tap('设置');tap('压缩与重试')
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
 tap('',cls='android.widget.EditText')
 guard();call(['shell','input','text','C1_R2%ssuccess'])
 nodes=ui('prompt-after-input')
 edits=[n for n in nodes if n.attrib.get('class')=='android.widget.EditText']
 if len(edits)!=1:raise RuntimeError('composer not unique')
 entered=edits[0].attrib.get('text','')
 (DEV/'prompt-observed.txt').write_text(entered,encoding='utf8')
 if entered.strip()!='C1_R2 success':raise RuntimeError('exact probe text not committed; stop before send')
 tap('发送')
 start=time.time();found=False;i=0
 while time.time()-start<90:
  nodes=ui('response-'+str(i));i+=1
  vals=[n.attrib.get('text','')+' '+n.attrib.get('content-desc','') for n in nodes]
  if any('请求失败' in v for v in vals):raise RuntimeError('app reports request failure')
  if any('C1 final success' in v for v in vals):found=True;break
  time.sleep(.5)
 if not found:raise RuntimeError('final response not observed')
 (DEV/'success.json').write_text(json.dumps({'appVisibleFinal':True,'apk':expected,'provider':'probe-c1-r2','prompt':'C1_R2 success','limitations':'pending counts and raw RPC frames not captured'},indent=2),encoding='utf8')
 print('C1 DEVICE SUCCESS: final text visible; review screenshots for tool cards',flush=True)

failed=False;server=None;reverse_set=False
try:main()
except Exception:
 failed=True;(DEV/'failure.txt').write_text(traceback.format_exc(),encoding='utf8');print(traceback.format_exc(),flush=True)
finally:
 if installed:
  try:
   for n in text(['shell','run-as',PKG,'ls','files/logs'],required=False).splitlines():
    if re.fullmatch(r'engine-\d{4}-\d{2}-\d{2}\.log',n):(DEV/n).write_text(ascat('files/logs/'+n,required=False),encoding='utf8')
  except Exception as e:(DEV/'diagnostic-error.txt').write_text(repr(e),encoding='utf8')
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
 try:
  (DEV/'ime-after.txt').write_text(text(['shell','settings','get','secure','default_input_method'],required=False).strip(),encoding='utf8')
  (DEV/'package-after.txt').write_text(package_path(),encoding='utf8')
  (DEV/'reverse-after.txt').write_text(text(['reverse','--list'],required=False),encoding='utf8')
 except Exception:pass
 (DEV/'temporary-path.txt').write_text(str(WORK),encoding='utf8')
 print('device test finished; inspect exact evidence',flush=True)
if failed:sys.exit(1)
'''
(out/'phone_c1_success.py').write_text(s+tail,encoding='utf8')
print('created device probe')
