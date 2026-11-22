import hashlib,json,os,subprocess,sys,zipfile
from pathlib import Path
root=Path(r"D:\PiAndroidTemp\workspaces\lead-r8-verify-20261107-7f3a9b\trace-build")
app=root/"app"; baseline=json.loads((root.parent/"build-run/INPUTS.json").read_text(encoding="utf-8"))
source=app/"lib/engine_service.dart"; source_hash=hashlib.file_digest(source.open("rb"),"sha256").hexdigest()
if source_hash!="21579811af416b10b3b7b3119ca97b3e365bc1534e791472261746363350b610": raise RuntimeError("trace source changed")
env=os.environ.copy(); local=root/"localappdata"; local.mkdir(exist_ok=True)
env.update({"JAVA_HOME":r"C:\Program Files\Java\jdk-22","ANDROID_HOME":r"D:\Android\sdk","ANDROID_SDK_ROOT":r"D:\Android\sdk","GRADLE_USER_HOME":r"F:\Gradle","LOCALAPPDATA":str(local),"PUB_CACHE":r"C:\Users\12648\AppData\Local\Pub\Cache"})
steps=[("pub",[r"F:\flutter-sdk\bin\flutter.bat","--suppress-analytics","pub","get","--offline"]),
       ("analyze",[r"F:\flutter-sdk\bin\dart.bat","analyze","lib"]),
       ("build",[r"F:\flutter-sdk\bin\flutter.bat","--suppress-analytics","build","apk","--debug","--target-platform","android-arm64","--no-pub"])]
for name,command in steps:
    print(name,"started",flush=True)
    with (root/(name+".stdout.log")).open("wb") as out,(root/(name+".stderr.log")).open("wb") as err:
        result=subprocess.run(command,cwd=app,env=env,stdout=out,stderr=err)
    data=(root/(name+".stdout.log")).read_bytes()+(root/(name+".stderr.log")).read_bytes()
    print(name,"exit",result.returncode,flush=True)
    if result.returncode: sys.exit(result.returncode)
    if name=="analyze" and b"No issues found" not in data: raise RuntimeError("analyze output not clean")
    if name=="build" and b"Built build" not in data: raise RuntimeError("build marker missing")
apk=app/"build/app/outputs/flutter-apk/app-debug.apk"
with zipfile.ZipFile(apk) as z:
    if z.testzip(): raise RuntimeError("APK zip corrupt")
    assets={n:hashlib.sha256(z.read("assets/flutter_assets/assets/engine/"+n)).hexdigest() for n in baseline["assets"]}
    if assets!=baseline["assets"]: raise RuntimeError("APK assets mismatch")
sha=hashlib.file_digest(apk.open("rb"),"sha256").hexdigest()
assert hashlib.file_digest(source.open("rb"),"sha256").hexdigest()==source_hash
record={"apkSha256":sha,"bytes":apk.stat().st_size,"assets":assets,"traceSourceSha256":source_hash,"baselineSourceSha256":baseline["engineServiceSha256"]}
(root/"BUILD-RESULT.json").write_text(json.dumps(record,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(json.dumps(record,ensure_ascii=False),flush=True)

