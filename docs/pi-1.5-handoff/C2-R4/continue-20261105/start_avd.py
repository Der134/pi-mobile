import json,os,socket,subprocess,time
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
avdhome=task/'android-avd'; name='pipocket_c2_r4_continue'; avd=avdhome/(name+'.avd'); avd.mkdir()
(avdhome/(name+'.ini')).write_text('avd.ini.encoding=UTF-8\npath='+str(avd)+'\ntarget=android-36\n',encoding='utf-8')
cfg={'avd.ini.encoding':'UTF-8','avd.id':name,'avd.name':name,'abi.type':'x86_64','hw.cpu.arch':'x86_64','hw.cpu.ncore':'4','hw.ramSize':'3072','hw.lcd.width':'1080','hw.lcd.height':'1920','hw.lcd.density':'420','hw.gpu.enabled':'yes','hw.gpu.mode':'swiftshader_indirect','disk.dataPartition.size':'4G','image.sysdir.1':'system-images/android-36/google_apis/x86_64/','tag.id':'google_apis','tag.display':'Google APIs','PlayStore.enabled':'no'}
(avd/'config.ini').write_text(''.join(k+' = '+v+'\n' for k,v in cfg.items()),encoding='utf-8')
env=dict(os.environ); env.update({'ANDROID_AVD_HOME':str(avdhome),'ANDROID_USER_HOME':str(task/'android-user'),'ANDROID_SDK_HOME':str(task/'android-user'),'ANDROID_SDK_ROOT':r'D:\Android\sdk','ANDROID_HOME':r'D:\Android\sdk'})
adb=r'D:\Android\sdk\platform-tools\adb.exe'
before=subprocess.run([adb,'devices','-l'],capture_output=True,timeout=20)
(out/'emulator-before.stdout').write_bytes(before.stdout);(out/'emulator-before.stderr').write_bytes(before.stderr)
if before.returncode: raise SystemExit('adb unavailable')
port=None
for n in range(5600,5620,2):
 sockets=[]
 try:
  for k in (n,n+1):
   s=socket.socket();s.bind(('127.0.0.1',k));sockets.append(s)
  if ('emulator-'+str(n)).encode() not in before.stdout: port=n;break
 except OSError: pass
 finally:
  for s in sockets:s.close()
if port is None:raise SystemExit('no free emulator port')
args=[r'D:\Android\sdk\emulator\emulator.exe','-avd',name,'-port',str(port),'-no-window','-no-snapshot','-no-boot-anim','-gpu','swiftshader_indirect']
so=(out/'emulator.stdout').open('wb');se=(out/'emulator.stderr').open('wb')
proc=subprocess.Popen(args,cwd=task,env=env,stdout=so,stderr=se,creationflags=subprocess.CREATE_NO_WINDOW)
info={'argv':args,'cwd':str(task),'pid':proc.pid,'serial':'emulator-'+str(port),'avd_path':str(avd),'booted':False}
(out/'emulator-run.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
for i in range(90):
 if proc.poll() is not None:break
 try:
  p=subprocess.run([adb,'-s',info['serial'],'shell','getprop','sys.boot_completed'],capture_output=True,timeout=5)
  if p.returncode==0 and p.stdout.strip()==b'1':info['booted']=True;break
 except subprocess.TimeoutExpired:pass
 time.sleep(2)
info['emulator_exit']=proc.poll()
(out/'emulator-run.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
print(json.dumps(info,indent=2),flush=True)
if not info['booted']:
 proc.terminate()
 try:proc.wait(timeout=10)
 except subprocess.TimeoutExpired:proc.kill();proc.wait()
 so.close();se.close()
 raise SystemExit(1)
so.close();se.close()
