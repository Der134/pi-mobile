import pathlib,subprocess,hashlib,json,os,shutil,time,zipfile,base64
out=pathlib.Path(__file__).parent;f=out/'final-ui';temp=pathlib.Path((f/'temp-path.txt').read_text().strip())
src=temp/'trace-repo/app';app=temp/'trace-build/app';android=app/'android'
if app.exists():raise RuntimeError('trace mirror exists')
app.mkdir(parents=True)
env=dict(os.environ,JAVA_HOME=r'C:\Program Files\Java\jdk-22',ANDROID_HOME=r'D:\Android\sdk',ANDROID_SDK_ROOT=r'D:\Android\sdk',GRADLE_USER_HOME=r'F:\Gradle',TEMP=str(temp/'test-tmp'),TMP=str(temp/'test-tmp'),TMPDIR=str(temp/'test-tmp'),DART_SUPPRESS_ANALYTICS='true')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as i:
  for b in iter(lambda:i.read(1048576),b''):h.update(b)
 return h.hexdigest()
def run(name,cmd,cwd,allowed=(0,)):
 t=time.time();print('START',name,flush=True)
 with (out/(name+'.stdout')).open('wb') as a,(out/(name+'.stderr')).open('wb') as b:p=subprocess.run(list(map(str,cmd)),cwd=cwd,env=env,stdout=a,stderr=b)
 r={'name':name,'argv':list(map(str,cmd)),'cwd':str(cwd),'exit':p.returncode,'seconds':round(time.time()-t,3)}
 with (out/'trace-build.jsonl').open('a',encoding='utf8') as z:z.write(json.dumps(r)+'\n')
 print('END',name,p.returncode,flush=True)
 if p.returncode not in allowed:raise RuntimeError(name)
run('trace-mirror-copy',['robocopy',src,app,'/E','/XD','build','.dart_tool','.gradle','.gradle-kotlin','/XF','key.properties','local.properties','/NFL','/NDL','/NJH','/NJS','/NP'],temp,tuple(range(8)))
checks=[]
for p in sorted(src.rglob('*')):
 if not p.is_file() or any(z in p.parts for z in ('.git','.dart_tool','build','.gradle','.gradle-kotlin')) or p.name in ('key.properties','local.properties'):continue
 q=app/p.relative_to(src);checks.append({'path':p.relative_to(src).as_posix(),'sha256':sha(p),'match':q.is_file() and sha(q)==sha(p)})
(out/'trace-source-mirror.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
if not all(x['match'] for x in checks):raise RuntimeError('trace mirror differs')
shared=pathlib.Path(r'F:\workspace\pi-mobile\pipocket\app\android')
for rel in ('gradlew','gradlew.bat','gradle/wrapper/gradle-wrapper.jar'):
 dst=android/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(shared/rel,dst)
 if sha(shared/rel)!=sha(dst):raise RuntimeError('wrapper mismatch')
(android/'key.properties').write_text('keyAlias=debug-placeholder\nkeyPassword=debug-placeholder\nstoreFile=debug-placeholder.keystore\nstorePassword=debug-placeholder\n',encoding='ascii')
lock=app/'pubspec.lock';before=lock.read_bytes()
run('trace-build-pub',[r'F:\flutter-sdk\bin\flutter.bat','pub','get','--offline','--enforce-lockfile'],app)
if lock.read_bytes().replace(b'\r\n',b'\n')!=before.replace(b'\r\n',b'\n'):raise RuntimeError('lock drift')
lock.write_bytes(before)
apk=app/'build/app/outputs/flutter-apk/app-debug.apk'
if apk.exists():raise RuntimeError('stale output')
define=base64.b64encode(b'C3_R3_TRACE=true').decode('ascii')
run('trace-gradle',[android/'gradlew.bat',':app:assembleDebug','-Ptarget-platform=android-arm64','-Pdart-defines='+define],android)
if 'BUILD SUCCESSFUL' not in (out/'trace-gradle.stdout').read_text(encoding='utf8',errors='replace'):raise RuntimeError('build marker missing')
with zipfile.ZipFile(apk) as z:
 if z.testzip():raise RuntimeError('bad APK')
 asset=hashlib.sha256(z.read('assets/flutter_assets/assets/engine/pi.tgz')).hexdigest()
 manifest=json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
if asset!='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c' or manifest.get('assetVersion')!=13 or manifest.get('piVersion')!='1.5.0':raise RuntimeError('asset mismatch')
dst=out/'pipocket-C3-R3-trace-debug.apk'
if dst.exists():raise RuntimeError('output exists')
shutil.copyfile(apk,dst);h=sha(apk)
if h!=sha(dst):raise RuntimeError('APK copy mismatch')
run('trace-badging',[r'D:\Android\sdk\build-tools\36.0.0\aapt.exe','dump','badging',dst],out)
if "package: name='com.pipocket.pipoc.debug'" not in (out/'trace-badging.stdout').read_text(encoding='utf8',errors='replace'):raise RuntimeError('package mismatch')
(out/'trace-apk-binding.json').write_text(json.dumps({'sha256':h,'bytes':dst.stat().st_size,'asset_sha256':asset,'asset_manifest':manifest,'source':str(apk),'instrumentation_patch_sha256':sha(out/'trace-only.patch'),'dart_define':'C3_R3_TRACE=true','source_count':len(checks),'lock_sha256':sha(lock),'debug_only':True},indent=2),encoding='utf8')
print('TRACE APK',h,flush=True)
