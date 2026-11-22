import hashlib
import json
from pathlib import Path
import subprocess
import sys
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'recovery-review/app'
case=sys.argv[1] if len(sys.argv)>1 else 'latest'
script=out/'cross-isolate.dart'
cmd=['F:/flutter-sdk/bin/dart.bat','--packages=.dart_tool/package_config.json',str(script)]
files=[root/'lib/engine_asset_transaction.dart',script]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before={str(p):sha(p) for p in files}
p=subprocess.run(cmd,cwd=root,capture_output=True)
(out/f'cross-isolate-{case}.stdout.log').write_bytes(p.stdout);(out/f'cross-isolate-{case}.stderr.log').write_bytes(p.stderr)
after={str(p):sha(p) for p in files}
data=json.loads(p.stdout) if p.returncode==0 else None
(out/f'CROSS-ISOLATE-{case.upper()}.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode,'inputs':before,'inputs_unchanged':before==after,'observation':data},indent=2),encoding='utf-8')
print('cross isolate exit',p.returncode,'inputs unchanged',before==after)
sys.exit(p.returncode if before==after else 2)
