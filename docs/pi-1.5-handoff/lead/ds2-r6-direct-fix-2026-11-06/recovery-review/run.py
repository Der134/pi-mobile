import hashlib
import json
from pathlib import Path
import subprocess
import sys

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'recovery-review/app'
name=sys.argv[1]
cmd=['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','test','--no-pub','test/concurrent_recovery_test.dart']
files=[root/'lib/engine_asset_transaction.dart',root/'lib/engine_setup.dart',root/'test/concurrent_recovery_test.dart',root/'assets/engine/engine_manifest.json']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={str(p):sha(p) for p in files}
p=subprocess.run(cmd,cwd=root,capture_output=True)
(out/f'{name}.stdout.log').write_bytes(p.stdout)
(out/f'{name}.stderr.log').write_bytes(p.stderr)
after={str(p):sha(p) for p in files}
(out/f'{name.upper()}.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode,'input_sha256':before,'inputs_unchanged':before==after},indent=2),encoding='utf-8')
print(name,'exit',p.returncode,'inputs_unchanged',before==after)
sys.exit(p.returncode if before==after else 2)
