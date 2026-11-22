import json
from pathlib import Path
import subprocess
import sys
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
cmd=['F:/flutter-sdk/bin/dart.bat','--packages=.dart_tool/package_config.json',str(out/'positive-r2-test.dart'),str(root/'negative-support'),str(root/'ds1-fsync-probe/support')]
p=subprocess.run(cmd,cwd=root/'app',capture_output=True)
(out/'positive-r2.stdout.log').write_bytes(p.stdout)
(out/'positive-r2.stderr.log').write_bytes(p.stderr)
(out/'POSITIVE-R2.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode},indent=2),encoding='utf-8')
print('positive r2 exit',p.returncode)
sys.exit(p.returncode)
