import os,subprocess,pathlib,time,json,hashlib,shutil,zipfile,sys
OUT=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R2\local-continuation')
ROOT=pathlib.Path((OUT/'temp-path.txt').read_text().strip());REPO=ROOT/'repo'; APP=ROOT/'build-mirror/app'
FLUTTER=pathlib.Path(r'F:\flutter-sdk\bin\flutter.bat')
attempt=sys.argv[1] if len(sys.argv)>1 else '1'
if attempt not in ('1','2'):raise ValueError('attempt must be 1 or 2')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def run(name,args,cwd,env,good=(0,)):
 name=name+'-'+attempt;t=time.time();print('START',name,flush=True)
 with (OUT/(name+'.stdout')).open('wb') as o,(OUT/(name+'.stderr')).open('wb') as e:
  try: code=subprocess.run([str(x) for x in args],cwd=cwd,env=env,stdout=o,stderr=e).returncode
  except Exception as x: e.write(str(x).encode());code=None
 with (OUT/'build-commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'name':name,'argv':list(map(str,args)),'cwd':str(cwd),'exit':code,'seconds':round(time.time()-t,3)})+'\n')
 print('END',name,'exit',code,'seconds',round(time.time()-t,3),flush=True)
 if code not in good:raise RuntimeError(name+' failed')
 return code
def main():
 if not pathlib.Path(r'F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore').is_file():raise RuntimeError('keystore precondition missing')
 checks=[json.loads(x) for x in (OUT/'checks.jsonl').read_text().splitlines()]
 if not any(x['name']=='analyze' and x['exit']==0 for x in checks):raise RuntimeError('analyze not passed')
 env=os.environ.copy();env.update({'JAVA_HOME':r'C:\Program Files\Java\jdk-22','ANDROID_HOME':r'D:\Android\sdk','ANDROID_SDK_ROOT':r'D:\Android\sdk','GRADLE_USER_HOME':str(ROOT/'gradle-home'),'TEMP':str(ROOT/'test-tmp'),'TMP':str(ROOT/'test-tmp'),'TMPDIR':str(ROOT/'test-tmp'),'DART_SUPPRESS_ANALYTICS':'true'})
 if attempt=='1':
  if APP.exists():raise RuntimeError('mirror exists')
  APP.mkdir(parents=True)
  run('robocopy',['robocopy',REPO/'app',APP,'/E','/XD','build','.dart_tool','.gradle','.gradle-kotlin','/XF','key.properties','local.properties','/NFL','/NDL','/NJH','/NJS','/NP'],ROOT,env,tuple(range(8)))
  (APP/'android/key.properties').write_text('keyAlias=debug-placeholder\nkeyPassword=debug-placeholder\nstoreFile=debug-placeholder.keystore\nstorePassword=debug-placeholder\n',encoding='ascii')
 lock=APP/'pubspec.lock'; orig=lock.read_bytes()
 run('build-pub-get',[FLUTTER,'pub','get','--offline','--enforce-lockfile'],APP,env)
 if lock.read_bytes().replace(b'\r\n',b'\n')!=orig.replace(b'\r\n',b'\n'):raise RuntimeError('lock semantic drift')
 lock.write_bytes(orig)
 run('flutter-build',[FLUTTER,'build','apk','--debug','--no-pub','--target-platform','android-arm64'],APP,env)
 log=((OUT/('flutter-build-'+attempt+'.stdout')).read_bytes()+(OUT/('flutter-build-'+attempt+'.stderr')).read_bytes()).decode('utf8','replace')
 if 'Built build' not in log:raise RuntimeError('build success marker missing')
 apk=APP/'build/app/outputs/flutter-apk/app-debug.apk'
 if not apk.is_file():raise RuntimeError('missing output')
 h=sha(apk)
 if h=='6d24e5bc3c71dd6b93cb2c61bc16e5cd487b4a72fcec44a5437d110acf58a22d':raise RuntimeError('same as historical APK')
 with zipfile.ZipFile(apk) as z:
  bad=z.testzip()
  if bad:raise RuntimeError('bad zip entry '+bad)
 dst=OUT/'pipocket-C3-local-debug.apk'
 if dst.exists():raise RuntimeError('do not overwrite APK')
 shutil.copyfile(apk,dst)
 if sha(dst)!=h or sha(apk)!=h:raise RuntimeError('copy digest mismatch')
 aapt=pathlib.Path(r'D:\Android\sdk\build-tools\36.0.0\aapt.exe')
 run('apk-badging',[aapt,'dump','badging',dst],OUT,env)
 (OUT/'apk-binding.json').write_text(json.dumps({'sha256':h,'bytes':dst.stat().st_size,'source':str(apk),'asset_sha256':sha(APP/'assets/engine/pi.tgz'),'lock_sha256':sha(lock),'build_attempt':attempt},indent=2),encoding='utf8')
 print('APK',h,dst,flush=True)
if __name__=='__main__':main()
