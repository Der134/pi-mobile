import json
from pathlib import Path
import subprocess
import sys
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'assetgate/app'
cmd=['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','test','--no-pub','test/runtime/engine_lifecycle_test.dart','--name','asset_gate_']
p=subprocess.run(cmd,cwd=root,capture_output=True)
(out/'gate-regressions.stdout.log').write_bytes(p.stdout)
(out/'gate-regressions.stderr.log').write_bytes(p.stderr)
(out/'GATE-REGRESSIONS.json').write_text(json.dumps({'argv':cmd,'cwd':str(root),'exit':p.returncode},indent=2),encoding='utf-8')
print('regressions exit',p.returncode)
sys.exit(p.returncode)
