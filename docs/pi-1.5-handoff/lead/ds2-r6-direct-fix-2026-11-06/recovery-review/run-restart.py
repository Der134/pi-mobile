import hashlib
import json
from pathlib import Path
import subprocess
import sys
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'restart-review/app'
case=sys.argv[1]
cmd=['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','test','--no-pub','test/runtime/engine_lifecycle_test.dart','--plain-name','asset_gate_restart_keeps_priority_over_synchronous_install']
files=[root/'lib/engine_service.dart',root/'test/runtime/engine_lifecycle_test.dart',root/'test/runtime/fixed_engine.dart']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={str(p):sha(p) for p in files}
p=subprocess.run(cmd,cwd=root,capture_output=True)
(out/f'restart-{case}.stdout.log').write_bytes(p.stdout)
(out/f'restart-{case}.stderr.log').write_bytes(p.stderr)
after={str(p):sha(p) for p in files}
(out/f'RESTART-{case.upper()}.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode,'inputs':before,'inputs_unchanged':before==after},indent=2),encoding='utf-8')
print(case,'exit',p.returncode,'inputs_unchanged',before==after)
sys.exit(p.returncode if before==after else 2)
