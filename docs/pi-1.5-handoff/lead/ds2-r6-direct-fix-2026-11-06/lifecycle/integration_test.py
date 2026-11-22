import hashlib
import json
from pathlib import Path
import subprocess
import sys

out = Path(__file__).parent
root = Path((out / 'ROOT.txt').read_text(encoding='utf-8'))
patch = out.parent / 'integration/owned-sessions-test.patch'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(patch) == '48df51c51945a01baa6c06b5c84c010c527d8e1937e375a17d9b2f8061bca676'
steps = []
for flag in (['--check'], []):
    cmd = ['git','-c','core.autocrlf=false','apply',*flag,str(patch)]
    r = subprocess.run(cmd, cwd=root, capture_output=True)
    steps.append({'argv': cmd, 'exit': r.returncode, 'stderr': r.stderr.decode(errors='replace')})
    assert r.returncode == 0
assert sha(root/'app/test/runtime/owned_sessions_security_test.dart') == '6e0e2d8ceca097b0e8d2272f951b343c31db5ea2a5b266b909464c316cf937cb'
cmd = ['F:/flutter-sdk/bin/flutter.bat', '--suppress-analytics', 'test', '--no-pub', 'test/runtime/owned_sessions_security_test.dart', '--reporter', 'expanded']
r = subprocess.run(cmd,cwd=root/'app',capture_output=True)
(out/'integration-test.stdout.log').write_bytes(r.stdout)
(out/'integration-test.stderr.log').write_bytes(r.stderr)
(out/'INTEGRATION-TEST.json').write_text(json.dumps({'steps': steps, 'argv': cmd, 'exit': r.returncode, 'test_sha256': sha(root/'app/test/runtime/owned_sessions_security_test.dart')}, indent=2), encoding='utf-8')
print('integration test exit',r.returncode)
sys.exit(r.returncode)
