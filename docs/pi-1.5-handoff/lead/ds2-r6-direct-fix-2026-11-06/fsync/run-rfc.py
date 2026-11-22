import json
from pathlib import Path
import subprocess
import sys

out = Path(__file__).parent
task = Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
cmd = ['F:/flutter-sdk/bin/dart.bat', '--packages=.dart_tool/package_config.json', str(out/'candidate-probe.dart'), str(task/'ds1-fsync-rfc')]
p = subprocess.run(cmd, cwd=task/'app', capture_output=True)
(out/'rfc.stdout.log').write_bytes(p.stdout)
(out/'rfc.stderr.log').write_bytes(p.stderr)
(out/'RFC-RUN.json').write_text(json.dumps({'argv':cmd, 'exit':p.returncode},indent=2),encoding='utf-8')
print('rfc exit',p.returncode)
sys.exit(p.returncode)
