import hashlib,json,os,shutil,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
base=Path((out/'baseline/location.txt').read_text(encoding='utf-8').strip())/'repo/app'
shared=Path(r'F:\workspace\pi-mobile\pipocket\app')
for f in ['android/gradlew','android/gradlew.bat','android/gradle/wrapper/gradle-wrapper.jar']:
 p=base/f; p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(shared/f,p)
key=base/'android/key.properties'
if key.exists():raise SystemExit('unexpected key.properties')
key.write_text('keyAlias=fake\nkeyPassword=fake\nstorePassword=fake\nstoreFile=fake.keystore\n',encoding='utf-8')
lib=base/'android/app/src/main/jniLibs/arm64-v8a/libast_grep.so'
if lib.exists():raise SystemExit('unexpected native artifact')
shutil.copyfile(out/'artifacts/ast-grep-build-1',lib)
env=dict(os.environ);env.update({'JAVA_HOME':r'C:\Program Files\Java\jdk-22','GRADLE_USER_HOME':r'F:\Gradle','ANDROID_HOME':r'D:\Android\sdk','ANDROID_SDK_ROOT':r'D:\Android\sdk'})
records=[]
def run(name,args,cwd):
 with (out/(name+'.stdout')).open('wb') as so,(out/(name+'.stderr')).open('wb') as se:
  try: code=subprocess.run(args,cwd=cwd,env=env,stdout=so,stderr=se,timeout=1200).returncode
  except (OSError,subprocess.TimeoutExpired) as e:se.write(str(e).encode());code=None
 records.append({'name':name,'cwd':str(cwd),'argv':args,'exit':code})
 (out/'app-build-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 print(name,code,flush=True)
 if code!=0:raise SystemExit(1)
run('flutter-pub-offline',[r'F:\flutter-sdk\bin\flutter.bat','pub','get','--offline'],base)
run('gradle-debug',[str(base/'android/gradlew.bat'),':app:assembleDebug','-Ptarget-platform=android-arm64'],base/'android')
apk=base/'build/app/outputs/flutter-apk/app-debug.apk'
if not apk.is_file():raise SystemExit('debug APK missing')
dest=out/'app-c2-cli-probe-debug.apk';shutil.copyfile(apk,dest)
print('apk',dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest(),flush=True)
