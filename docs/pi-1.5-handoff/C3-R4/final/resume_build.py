from pathlib import Path
import subprocess,os,json,time,hashlib,zipfile,shutil
out=Path(__file__).parent;temp=Path((out.parent/'temp-path.txt').read_text().strip());app=temp/'build-mirror-final/app';apk=app/'build/app/outputs/flutter-apk/app-debug.apk';env=dict(os.environ,JAVA_HOME=r'C:\Program Files\Java\jdk-22',ANDROID_HOME=r'D:\Android\sdk',ANDROID_SDK_ROOT=r'D:\Android\sdk',GRADLE_USER_HOME=r'F:\Gradle',TEMP=str(temp/'test-tmp-final'),TMP=str(temp/'test-tmp-final'),LOCALAPPDATA=str(temp/'isolated-localappdata'),PUB_CACHE=r'C:\Users\12648\AppData\Local\Pub\Cache',DART_SUPPRESS_ANALYTICS='true')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def run(name,args):
 t=time.time(); p=subprocess.run(args,cwd=app,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);(out/(name+'.stdout')).write_bytes(p.stdout);(out/(name+'.stderr')).write_bytes(p.stderr)
 with (out/'resume-build-commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'name':name,'argv':args,'cwd':str(app),'exit':p.returncode,'seconds':round(time.time()-t,3),'localAppData':env['LOCALAPPDATA'],'pubCache':env['PUB_CACHE']})+'\n')
 print(name,p.returncode,flush=True);return p.returncode
lock=app/'pubspec.lock';before=lock.read_bytes()
if run('pub-cache-explicit',[r'F:\flutter-sdk\bin\flutter.bat','pub','get','--offline','--enforce-lockfile']):raise RuntimeError('pub get')
after=lock.read_bytes()
if before.replace(b'\r\n',b'\n')!=after.replace(b'\r\n',b'\n'):raise RuntimeError('lock mismatch')
lock.write_bytes(before)
if apk.exists():raise RuntimeError('existing APK')
args=[r'F:\flutter-sdk\bin\flutter.bat','build','apk','--debug','--no-pub','--target-platform','android-arm64']
if run('flutter-build-isolated',args):
 if run('flutter-build-isolated-retry',args):raise RuntimeError('flutter build twice failed')
 name='flutter-build-isolated-retry'
else:name='flutter-build-isolated'
if 'Built build' not in (out/(name+'.stdout')).read_text(encoding='utf8',errors='replace'):raise RuntimeError('missing built marker')
if not apk.exists():raise RuntimeError('missing apk')
h=sha(apk)
if h=='11994062340c6544494f90a2317e202e3c72b2ce0937a5561f17ad0838e294bb':raise RuntimeError('same as old APK')
with zipfile.ZipFile(apk) as z:
 if z.testzip():raise RuntimeError('APK ZIP failed')
 asset=hashlib.sha256(z.read('assets/flutter_assets/assets/engine/pi.tgz')).hexdigest();manifest=json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
if asset!='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c' or manifest!={'assetVersion':13,'piVersion':'1.5.0'}:raise RuntimeError('asset mismatch')
dst=out/'pipocket-C3-R4-debug.apk'
if dst.exists():raise RuntimeError('output exists')
shutil.copyfile(apk,dst)
if sha(dst)!=h or sha(apk)!=h:raise RuntimeError('copy mismatch')
if run('apk-badging',[r'D:\Android\sdk\build-tools\36.0.0\aapt.exe','dump','badging',str(dst)]):raise RuntimeError('badging failed')
if "package: name='com.pipocket.pipoc.debug'" not in (out/'apk-badging.stdout').read_text(encoding='utf8',errors='replace'):raise RuntimeError('wrong package')
(out/'apk-binding.json').write_text(json.dumps({'sha256':h,'bytes':dst.stat().st_size,'asset_sha256':asset,'asset_manifest':manifest,'lock_sha256':sha(lock),'mirror_source':str(apk),'source_archive_sha256':json.loads((out/'frozen.json').read_text())['sha256'],'package':'com.pipocket.pipoc.debug','startup_experimental_patch_included':False,'composer_overflow_patch_included':True,'localappdata_override':env['LOCALAPPDATA'],'pub_cache':env['PUB_CACHE']},indent=2),encoding='utf8');print('APK',h,flush=True)
