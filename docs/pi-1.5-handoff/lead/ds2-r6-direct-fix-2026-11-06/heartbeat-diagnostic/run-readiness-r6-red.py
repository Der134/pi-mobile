import hashlib,json,os,pathlib,shutil,subprocess,uuid
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
src=pathlib.Path('D:/PiAndroidTemp/workspaces/readiness-review-60f61f00efc34e01a8532b4a0ac0910b/app')
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
engine=src/'lib/engine_service.dart'
verify=json.loads((out.parent/'matrix/readiness/request-driven-r6/READINESS-PATCH-VERIFY.json').read_text())
expected=verify['files']['lib/engine_service.dart']['after']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(engine)==expected
root=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('readiness-review-'+uuid.uuid4().hex);dst=root/'app';dst.mkdir(parents=True)
for name in ['lib','test/runtime','assets','.dart_tool']:
    if (src/name).exists():shutil.copytree(src/name,dst/name)
for name in ['pubspec.yaml','pubspec.lock','analysis_options.yaml','.metadata']:
    if (src/name).exists():shutil.copyfile(src/name,dst/name)
assert sha(dst/'lib/engine_service.dart')==expected
test=out/'readiness-r6-write-red_test.dart';shutil.copyfile(test,dst/'test/runtime/readiness_r6_write_red_test.dart')
env=os.environ.copy();env.update({'JAVA_HOME':'C:/Program Files/Java/jdk-22','ANDROID_HOME':'D:/Android/sdk','ANDROID_SDK_ROOT':'D:/Android/sdk','PUB_CACHE':'C:/Users/12648/AppData/Local/Pub/Cache','LOCALAPPDATA':str(root/'localappdata')})
(root/'localappdata').mkdir()
argv=['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','test','--no-pub','test/runtime/readiness_r6_write_red_test.dart']
p=subprocess.run(argv,cwd=dst,env=env,capture_output=True,timeout=120)
(out/'READINESS-R6-WRITE-RED.stdout.log').write_bytes(p.stdout);(out/'READINESS-R6-WRITE-RED.stderr.log').write_bytes(p.stderr)
result={'root':str(root),'argv':argv,'exit':p.returncode,'engineSha256':expected,'testSha256':sha(test),'stdoutSha256':hashlib.sha256(p.stdout).hexdigest(),'stderrSha256':hashlib.sha256(p.stderr).hexdigest()}
(out/'READINESS-R6-WRITE-RED.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps(result))
