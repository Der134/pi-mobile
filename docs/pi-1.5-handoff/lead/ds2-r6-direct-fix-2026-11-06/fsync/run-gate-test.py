import json
from pathlib import Path
import subprocess
import sys
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
which=sys.argv[1]
cmd=['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','test','--no-pub','test/runtime/engine_lifecycle_test.dart','--plain-name','install_page_rejects_while_real_engine_service_running']
p=subprocess.run(cmd,cwd=root/'assetgate/app',capture_output=True)
(out/f'gate-{which}.stdout.log').write_bytes(p.stdout)
(out/f'gate-{which}.stderr.log').write_bytes(p.stderr)
(out/f'GATE-{which.upper()}.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode},indent=2),encoding='utf-8')
print('gate',which,'exit',p.returncode)
sys.exit(p.returncode)
