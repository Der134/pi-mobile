import hashlib,json,os,shutil,subprocess,zipfile
from pathlib import Path
out=Path(__file__).resolve().parent;task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
base=Path((out/'baseline/location.txt').read_text(encoding='utf-8').strip())/'repo/app'
lib=base/'android/app/src/main/jniLibs/arm64-v8a/libast_grep.so';holding=task/'baseline-held-libast_grep.so'
if not lib.is_file() or holding.exists():raise SystemExit('unexpected fixture state')
before=hashlib.sha256(lib.read_bytes()).hexdigest()
env=dict(os.environ);env.update({'JAVA_HOME':r'C:\Program Files\Java\jdk-22','GRADLE_USER_HOME':r'F:\Gradle','ANDROID_HOME':r'D:\Android\sdk','ANDROID_SDK_ROOT':r'D:\Android\sdk'})
args=[str(base/'android/gradlew.bat'),':app:assembleDebug','-Ptarget-platform=android-arm64']
os.replace(lib,holding);code=None
try:
 with (out/'baseline-apk-build.stdout').open('wb') as so,(out/'baseline-apk-build.stderr').open('wb') as se:
  try:code=subprocess.run(args,cwd=base/'android',env=env,stdout=so,stderr=se,timeout=1200).returncode
  except (OSError,subprocess.TimeoutExpired) as e:se.write(str(e).encode());code=None
finally:
 os.replace(holding,lib)
after=hashlib.sha256(lib.read_bytes()).hexdigest()
result={'argv':args,'cwd':str(base/'android'),'exit':code,'fixture_lib_before':before,'fixture_lib_after':after,'restored':before==after}
(out/'baseline-apk-build.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
if code!=0 or before!=after:raise SystemExit(1)
apk=base/'build/app/outputs/flutter-apk/app-debug.apk';dest=out/'app-baseline-debug.apk';shutil.copyfile(apk,dest)
with zipfile.ZipFile(dest) as z:
 if z.testzip() is not None or 'lib/arm64-v8a/libast_grep.so' in z.namelist():raise SystemExit('baseline integrity failed')
h=hashlib.sha256(dest.read_bytes()).hexdigest();candidate=out/'app-c2-cli-probe-debug.apk'
info={'baseline_bytes':dest.stat().st_size,'baseline_sha256':h,'candidate_bytes':candidate.stat().st_size,'apk_difference_bytes':candidate.stat().st_size-dest.stat().st_size}
(out/'apk-delta.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
print(json.dumps(info,indent=2))
