import json,os,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
avdhome=task/'android-avd'; avdhome.mkdir(exist_ok=True)
userhome=task/'android-user'; userhome.mkdir(exist_ok=True); (userhome/'.android').mkdir(exist_ok=True)
env=dict(os.environ); env.update({'ANDROID_AVD_HOME':str(avdhome),'ANDROID_USER_HOME':str(userhome),'ANDROID_SDK_HOME':str(userhome),'ANDROID_SDK_ROOT':r'D:\Android\sdk','ANDROID_HOME':r'D:\Android\sdk'})
avdmanager=r'D:\Android\sdk\cmdline-tools\latest\bin\avdmanager.bat'
args=[avdmanager,'create','avd','--name','pipocket_c2_r4_retry','--package','system-images;android-36;google_apis;x86_64']
try: p=subprocess.run(args,input=b'no\n',capture_output=True,env=env,cwd=task,timeout=120); code=p.returncode; so=p.stdout; se=p.stderr
except (OSError,subprocess.TimeoutExpired) as e: code=None; so=getattr(e,'stdout',None) or b'';se=str(e).encode()
(out/'avd-retry.stdout').write_bytes(so); (out/'avd-retry.stderr').write_bytes(se)
(out/'avd-retry.json').write_text(json.dumps({'argv':args,'cwd':str(task),'exit':code,'environment':{k:env[k] for k in ['ANDROID_AVD_HOME','ANDROID_USER_HOME','ANDROID_SDK_HOME','ANDROID_SDK_ROOT','ANDROID_HOME']}},indent=2),encoding='utf-8')
print('AVD create exit',code)
if code: raise SystemExit(1)