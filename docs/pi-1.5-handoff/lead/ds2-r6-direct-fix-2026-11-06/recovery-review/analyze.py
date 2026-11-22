import hashlib
import json
from pathlib import Path
import subprocess
import sys
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'recovery-review/app'
files=[root/'lib/engine_asset_transaction.dart',root/'test/concurrent_recovery_test.dart',root/'test/recovery_mutual_test.dart']
fp=lambda:{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
before=fp()
cmd=['F:/flutter-sdk/bin/dart.bat','analyze','lib','test/concurrent_recovery_test.dart','test/recovery_mutual_test.dart']
p=subprocess.run(cmd,cwd=root,capture_output=True)
(out/'analyze.stdout.log').write_bytes(p.stdout);(out/'analyze.stderr.log').write_bytes(p.stderr)
after=fp()
(out/'ANALYZE.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode,'inputs':before,'inputs_unchanged':before==after},indent=2),encoding='utf-8')
print('analyze exit',p.returncode,'inputs unchanged',before==after)
sys.exit(p.returncode if before==after else 2)
