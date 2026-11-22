import pathlib,subprocess,hashlib,json,os,shutil,time,zipfile,sys
out=pathlib.Path(__file__).parent;temp=pathlib.Path((out.parent/'temp-path.txt').read_text().strip())
repo=temp/'repo-fix';app=repo/'app';mirror=temp/'build-mirror-v2/app';android=mirror/'android'
shared=pathlib.Path(r'F:\workspace\pi-mobile\pipocket\app\android')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def run(name,args,cwd,env,ok=(0,)):
 t=time.time();print('START',name,flush=True)
 with (out/(name+'.stdout')).open('wb') as a,(out/(name+'.stderr')).open('wb') as b:
  p=subprocess.run(list(map(str,args)),cwd=cwd,env=env,stdout=a,stderr=b)
 row={'name':name,'argv':list(map(str,args)),'cwd':str(cwd),'exit':p.returncode,'seconds':round(time.time()-t,3)}
 with (out/'build-commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
 print('END',name,p.returncode,flush=True)
 if p.returncode not in ok:raise RuntimeError(name)
 return p
if not (out/'frozen.json').exists():raise RuntimeError('source not frozen')
if not any(json.loads(x)['name']=='analyze' and json.loads(x)['exit']==0 for x in (out.parent/'final-v2-checks/final-checks.jsonl').read_text().splitlines()) or 'No issues found!' not in (out.parent/'final-v2-checks/analyze.stdout').read_text(encoding='utf8'):raise RuntimeError('analyze not passed')
for p in [r'C:\Program Files\Java\jdk-22\bin\java.exe',r'F:\Gradle',r'D:\Android\sdk',r'F:\flutter-sdk\bin\flutter.bat',r'F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore']:
 if not pathlib.Path(p).exists():raise RuntimeError('precondition missing '+p)
if mirror.exists():raise RuntimeError('mirror exists')
mirror.mkdir(parents=True)
env=os.environ.copy();env.update({'JAVA_HOME':r'C:\Program Files\Java\jdk-22','ANDROID_HOME':r'D:\Android\sdk','ANDROID_SDK_ROOT':r'D:\Android\sdk','GRADLE_USER_HOME':r'F:\Gradle','TEMP':str(temp/'test-tmp-v2'),'TMP':str(temp/'test-tmp-v2'),'TMPDIR':str(temp/'test-tmp-v2'),'DART_SUPPRESS_ANALYTICS':'true','LOCALAPPDATA':str(temp/'isolated-localappdata'),'PUB_CACHE':r'C:\Users\12648\AppData\Local\Pub\Cache'})
run('mirror-copy',['robocopy',app,mirror,'/E','/XD','build','.dart_tool','.gradle','.gradle-kotlin','/XF','key.properties','local.properties','/NFL','/NDL','/NJH','/NJS','/NP'],temp,env,tuple(range(8)))
rows=json.loads((out.parent/'final-v2-checks/source-before.json').read_text())
comparisons=[]
for row in rows:
 if not row['path'].startswith('app/'):continue
 relative=pathlib.PurePosixPath(row['path']).relative_to('app')
 if relative.name in ('key.properties','local.properties'):continue
 dst=mirror.joinpath(*relative.parts)
 comparisons.append({'path':str(relative),'match':dst.is_file() and sha(dst)==row['sha256']})
(out/'mirror-comparison.json').write_text(json.dumps(comparisons,indent=2),encoding='utf8')
if not all(x['match'] for x in comparisons):raise RuntimeError('mirror differs')
for rel in ['gradlew','gradlew.bat','gradle/wrapper/gradle-wrapper.jar']:
 src=shared/rel;dst=android/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
 if sha(src)!=sha(dst):raise RuntimeError('wrapper')
(android/'key.properties').write_text('keyAlias=debug-placeholder\nkeyPassword=debug-placeholder\nstoreFile=debug-placeholder.keystore\nstorePassword=debug-placeholder\n',encoding='ascii')
lock=mirror/'pubspec.lock';before=lock.read_bytes()
run('build-pub-get',[r'F:\flutter-sdk\bin\flutter.bat','pub','get','--offline','--enforce-lockfile'],mirror,env)
if lock.read_bytes().replace(b'\r\n',b'\n')!=before.replace(b'\r\n',b'\n'):raise RuntimeError('lock differs')
lock.write_bytes(before)
apk=mirror/'build/app/outputs/flutter-apk/app-debug.apk'
if apk.exists():raise RuntimeError('refuse stale APK')
run('flutter-build',[r'F:\flutter-sdk\bin\flutter.bat','build','apk','--debug','--no-pub','--target-platform','android-arm64'],mirror,env)
if 'Built build' not in (out/'flutter-build.stdout').read_text(encoding='utf8',errors='replace'):raise RuntimeError('missing build marker')
if not apk.is_file():raise RuntimeError('missing APK')
h=sha(apk)
if h in ('6d24e5bc3c71dd6b93cb2c61bc16e5cd487b4a72fcec44a5437d110acf58a22d','b74844f5d4a2ba1de71a0a8b32f329a592e087703f8e562d7af09101fc450dc2','11994062340c6544494f90a2317e202e3c72b2ce0937a5561f17ad0838e294bb','eec9bcfbe5175984016d3f56e28306b2e2fac609e6a1ca25d0bfcd00fdd0a771'):raise RuntimeError('old APK detected')
with zipfile.ZipFile(apk) as z:
 if z.testzip():raise RuntimeError('bad apk')
 asset=hashlib.sha256(z.read('assets/flutter_assets/assets/engine/pi.tgz')).hexdigest()
 manifest=json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
if asset!='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c' or manifest.get('assetVersion')!=13 or manifest.get('piVersion')!='1.5.0':raise RuntimeError('asset mismatch')
dst=out/'pipocket-C3-R4-v2-debug.apk'
if dst.exists():raise RuntimeError('output exists')
shutil.copyfile(apk,dst)
if sha(dst)!=h or sha(apk)!=h:raise RuntimeError('copy mismatch')
run('apk-badging',[r'D:\Android\sdk\build-tools\36.0.0\aapt.exe','dump','badging',dst],out,env)
if "package: name='com.pipocket.pipoc.debug'" not in (out/'apk-badging.stdout').read_text(encoding='utf8',errors='replace'):raise RuntimeError('wrong package')
(out/'apk-binding.json').write_text(json.dumps({'sha256':h,'bytes':dst.stat().st_size,'asset_sha256':asset,'asset_manifest':manifest,'lock_sha256':sha(lock),'mirror_source':str(apk),'mirror_compared_files':len(comparisons),'package':'com.pipocket.pipoc.debug','startup_experimental_patch_included':False,'composer_overflow_patch_included':True},indent=2),encoding='utf8')
print('APK READY',h,flush=True)
