import json
from pathlib import Path
import subprocess
import sys

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
cmd=['F:/flutter-sdk/bin/dart.bat','--packages=.dart_tool/package_config.json',str(out/'entry-fix-test.dart'),str(root/'ds1-fsync-rfc/support')]
p=subprocess.run(cmd,cwd=root/'app',capture_output=True)
(out/'entry-test.stdout.log').write_bytes(p.stdout)
(out/'entry-test.stderr.log').write_bytes(p.stderr)
(out/'ENTRY-TEST.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode},indent=2),encoding='utf-8')
print('entry test exit',p.returncode)
sys.exit(p.returncode)
