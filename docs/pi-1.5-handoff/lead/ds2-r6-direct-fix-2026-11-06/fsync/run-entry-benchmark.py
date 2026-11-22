import json
from pathlib import Path
import subprocess
import sys

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
cmd=['F:/flutter-sdk/bin/dart.bat','--packages=.dart_tool/package_config.json',str(out/'entry-check-benchmark.dart'),str(root/'ds1-fsync-rfc/support')]
p=subprocess.run(cmd,cwd=root/'app',capture_output=True)
(out/'entry-benchmark.stdout.log').write_bytes(p.stdout)
(out/'entry-benchmark.stderr.log').write_bytes(p.stderr)
(out/'ENTRY-BENCHMARK.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode},indent=2),encoding='utf-8')
print('benchmark exit',p.returncode)
sys.exit(p.returncode)
