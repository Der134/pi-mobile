from pathlib import Path
import subprocess,sys,hashlib,json,time
root=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app')
dest=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix/readiness')
name=sys.argv[1]
assert name in ('listener-red.log','listener-green.log','stale-generation.log','driven-red.log','driven-green.log','epoch-green.log','review-r1-red.log','review-r1-green.log','review-r2-green.log','review-r3-green.log','review-r4-red.log','review-r4-green.log','review-r6-red.log','review-r6-green.log')
out=dest/name
assert not out.exists()
p=subprocess.run(['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','test/runtime/engine_readiness_test.dart'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=120)
out.write_bytes(p.stdout)
print(json.dumps({'file':str(out),'exit':p.returncode,'sha256':hashlib.sha256(p.stdout).hexdigest(),'bytes':len(p.stdout)}))
raise SystemExit(p.returncode)
