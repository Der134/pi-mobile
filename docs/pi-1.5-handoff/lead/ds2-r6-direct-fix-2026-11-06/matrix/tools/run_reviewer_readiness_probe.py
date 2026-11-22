from pathlib import Path
import subprocess,hashlib,json
source=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic/readiness-r6-write-red_test.dart')
root=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app')
target=root/'test/runtime/readiness_reviewer_r6_test.dart'
dest=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix/readiness/reviewer-r6-green.log')
sha=lambda b:hashlib.sha256(b).hexdigest()
data=source.read_bytes();assert sha(data)=='27537df077e7a4ee5da74f275a386102847b262862542842fdd9862a797b72aa'
assert not target.exists() and not dest.exists()
target.write_bytes(data)
try:
 p=subprocess.run(['F:/flutter-sdk/bin/flutter.bat','test','--no-pub',str(target.relative_to(root))],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60)
 assert target.read_bytes()==data and source.read_bytes()==data
 dest.write_bytes(p.stdout)
 print(json.dumps({'exit':p.returncode,'testInputSha256':sha(data),'logSha256':sha(p.stdout),'bytes':len(p.stdout)}))
finally:
 if target.exists():target.unlink()
assert not target.exists()
raise SystemExit(p.returncode)
