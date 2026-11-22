import os,pathlib,subprocess,time,shutil,hashlib,json,zipfile
OUT=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R2\local-continuation')
ROOT=pathlib.Path((OUT/'temp-path.txt').read_text().strip());APP=ROOT/'build-mirror/app'
SHARED=pathlib.Path(r'F:\workspace\pi-mobile\pipocket\app\android')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 android=APP/'android'
 for rel in ['gradlew','gradlew.bat','gradle/wrapper/gradle-wrapper.jar']:
  src=SHARED/rel; dst=android/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
  if sha(src)!=sha(dst):raise RuntimeError('wrapper copy')
 env=os.environ.copy();env.update({'JAVA_HOME':r'C:\Program Files\Java\jdk-22','ANDROID_HOME':r'D:\Android\sdk','ANDROID_SDK_ROOT':r'D:\Android\sdk','GRADLE_USER_HOME':r'F:\Gradle','TEMP':str(ROOT/'test-tmp'),'TMP':str(ROOT/'test-tmp'),'TMPDIR':str(ROOT/'test-tmp'),'DART_SUPPRESS_ANALYTICS':'true'})
 srcapk=APP/'build/app/outputs/flutter-apk/app-debug.apk'
 if srcapk.exists():raise RuntimeError('preexisting APK; refuse stale output')
 cmd=[str(android/'gradlew.bat'),':app:assembleDebug','-Ptarget-platform=android-arm64']
 t=time.time();print('START gradle assembleDebug',flush=True)
 with (OUT/'gradle-build.stdout').open('wb') as o,(OUT/'gradle-build.stderr').open('wb') as e:
  p=subprocess.run(cmd,cwd=android,env=env,stdout=o,stderr=e)
 info={'argv':cmd,'cwd':str(android),'exit':p.returncode,'seconds':round(time.time()-t,3),'gradle_user_home':env['GRADLE_USER_HOME']}
 (OUT/'gradle-build.json').write_text(json.dumps(info,indent=2),encoding='utf8')
 print('END gradle exit',p.returncode,'seconds',info['seconds'],flush=True)
 log=(OUT/'gradle-build.stdout').read_text(encoding='utf8',errors='replace')
 if p.returncode!=0 or 'BUILD SUCCESSFUL' not in log:raise RuntimeError('Gradle build did not succeed')
 if not srcapk.is_file():raise RuntimeError('missing output')
 apkhash=sha(srcapk)
 if apkhash=='6d24e5bc3c71dd6b93cb2c61bc16e5cd487b4a72fcec44a5437d110acf58a22d':raise RuntimeError('same as historical APK')
 with zipfile.ZipFile(srcapk) as z:
  bad=z.testzip()
  if bad:raise RuntimeError('bad zip '+bad)
  asset=hashlib.sha256(z.read('assets/flutter_assets/assets/engine/pi.tgz')).hexdigest()
  man=json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
  if asset!='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c' or man.get('assetVersion')!=13 or man.get('piVersion')!='1.5.0':raise RuntimeError('embedded asset mismatch')
 outapk=OUT/'pipocket-C3-local-debug.apk'
 if outapk.exists():raise RuntimeError('output exists')
 shutil.copyfile(srcapk,outapk)
 if sha(outapk)!=apkhash or sha(srcapk)!=apkhash:raise RuntimeError('apk mismatch')
 aapt=pathlib.Path(r'D:\Android\sdk\build-tools\36.0.0\aapt.exe')
 badging=subprocess.run([str(aapt),'dump','badging',str(outapk)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 (OUT/'apk-badging.stdout').write_bytes(badging.stdout);(OUT/'apk-badging.stderr').write_bytes(badging.stderr)
 if badging.returncode:raise RuntimeError('aapt failed')
 txt=badging.stdout.decode('utf8','replace')
 if "package: name='com.pipocket.pipoc.debug'" not in txt:raise RuntimeError('wrong applicationId')
 bind={'apk_sha256':apkhash,'bytes':srcapk.stat().st_size,'asset_sha256':asset,'manifest':man,'lock_sha256':sha(APP/'pubspec.lock'),'debug_package':'com.pipocket.pipoc.debug','source_path':str(srcapk),'gradle':info,'fixed_extension_archive_sha256':sha(pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3\fixed-npm.tgz'))}
 (OUT/'apk-binding.json').write_text(json.dumps(bind,indent=2),encoding='utf8')
 print('APK READY',apkhash,flush=True)
if __name__=='__main__':main()
