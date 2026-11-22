import json
import subprocess
import sys
from pathlib import Path

out = Path(__file__).parent
root = Path((out / 'ROOT.txt').read_text(encoding='utf-8'))
case = sys.argv[1]
commands = {
    'red': ['F:/flutter-sdk/bin/flutter.bat', 'test', '--no-pub', 'test/runtime/engine_lifecycle_test.dart', '--plain-name', 'fgs_success_inside_native_deadline_keeps_automatic_restart_running'],
    'green': ['F:/flutter-sdk/bin/flutter.bat', 'test', '--no-pub', 'test/runtime/engine_lifecycle_test.dart', '--plain-name', 'fgs_success_inside_native_deadline_keeps_automatic_restart_running'],
    'lifecycle': ['F:/flutter-sdk/bin/flutter.bat', 'test', '--no-pub', 'test/runtime/engine_lifecycle_test.dart', 'test/runtime/foreground_resume_test.dart'],
    'analyze': ['F:/flutter-sdk/bin/dart.bat', 'analyze'],
}
cmd = commands[case]
result = subprocess.run(cmd, cwd=root / 'app', capture_output=True)
(out / f'{case}.stdout.log').write_bytes(result.stdout)
(out / f'{case}.stderr.log').write_bytes(result.stderr)
(out / f'{case}.json').write_text(json.dumps({'argv': cmd, 'cwd': str(root / 'app'), 'exit': result.returncode}, indent=2), encoding='utf-8')
print(json.dumps({'case': case, 'exit': result.returncode}))
sys.exit(result.returncode)
