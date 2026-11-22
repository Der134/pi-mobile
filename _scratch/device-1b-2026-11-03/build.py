import json,os,subprocess
from pathlib import Path
evidence=Path(__file__).resolve().parent
location=json.loads((evidence/'build-location.json').read_text())
root=Path(location['root'])
profile=root/'tool-local-app-data';profile.mkdir(exist_ok=True)
env=dict(os.environ)
env['PUB_CACHE']=os.environ.get('PUB_CACHE',str(Path(os.environ['LOCALAPPDATA'])/'Pub/Cache'))
env['LOCALAPPDATA']=str(profile)
env['CI']='true'
env['FLUTTER_SUPPRESS_ANALYTICS']='true'
command=['F:/flutter-sdk/bin/flutter.bat','--no-version-check','build','apk','--debug','--no-pub',
         '--target','lib/probe_main.dart','--target-platform','android-arm64','--build-name','0.0.1-probe','--build-number','1']
print('COMMAND',subprocess.list2cmdline(command),flush=True)
print('TOOLS',json.dumps({k:env.get(k) for k in ['JAVA_HOME','GRADLE_USER_HOME','ANDROID_HOME','PUB_CACHE']}),flush=True)
raise SystemExit(subprocess.call(command,cwd=location['app'],env=env))
