import json
from pathlib import Path
import subprocess
import sys

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
cmd=['F:/flutter-sdk/bin/dart.bat','--packages=.dart_tool/package_config.json',str(out/'negative-install-test.dart'),str(root/'negative-support'),str(root/'entry-negative-archives/npm-duplicate.tgz'),str(root/'entry-negative-archives/npm-missing.tgz')]
p=subprocess.run(cmd,cwd=root/'app',capture_output=True)
(out/'negative-test.stdout.log').write_bytes(p.stdout)
(out/'negative-test.stderr.log').write_bytes(p.stderr)
(out/'NEGATIVE-TEST.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode},indent=2),encoding='utf-8')
print('negative test exit',p.returncode)
sys.exit(p.returncode)
