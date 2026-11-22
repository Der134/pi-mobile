from pathlib import Path
import subprocess,json,hashlib,time,os
root=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app')
dest=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix/readiness/request-driven-r6')
dest.mkdir(exist_ok=True)
def snapshot():
    files=sorted(list((root/'lib').rglob('*.dart'))+list((root/'test/runtime').rglob('*.dart'))+[root/'pubspec.yaml',root/'pubspec.lock',root/'.dart_tool/package_config.json'])
    return {str(p.relative_to(root)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
before=snapshot()
(dest/'SOURCE-BEFORE.json').write_text(json.dumps(before,indent=2)+'\n',encoding='utf8')
commands=[('analyze-final.log',['F:/flutter-sdk/bin/dart.bat','analyze']),('runtime-final.log',['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','test/runtime/engine_readiness_test.dart','test/runtime/engine_lifecycle_test.dart'])]
record={}
for name,cmd in commands:
    path=dest/name
    assert not path.exists()
    start=time.monotonic()
    p=subprocess.run(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=300)
    elapsed=time.monotonic()-start
    path.write_bytes(p.stdout)
    clean = name != 'analyze-final.log' or b'No issues found!' in p.stdout
    record[name]={'exit':p.returncode,'analyzeClean':clean,'elapsedSeconds':elapsed,'sha256':hashlib.sha256(p.stdout).hexdigest(),'bytes':len(p.stdout)}
    print(name,record[name],flush=True)
    if p.returncode or not clean: break
(dest/'READINESS-TESTS.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
after=snapshot()
(dest/'SOURCE-AFTER.json').write_text(json.dumps(after,indent=2)+'\n',encoding='utf8')
same=before==after
(dest/'SOURCE-COMPARISON.json').write_text(json.dumps({'filesBefore':len(before),'filesAfter':len(after),'identical':same,'added':sorted(set(after)-set(before)),'removed':sorted(set(before)-set(after)),'changed':sorted(k for k in set(before)&set(after) if before[k]!=after[k])},indent=2)+'\n',encoding='utf8')
if not same or len(record)!=2 or any(x['exit']!=0 or not x['analyzeClean'] for x in record.values()): raise SystemExit(1)
