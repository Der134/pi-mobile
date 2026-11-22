from pathlib import Path
import hashlib,shutil,json
base=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06')
dest=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix/candidate-managed-version-v6')
for name in ('managed-candidate-results.json','probe-test.cjs','managed-race-results.json','probe-race.cjs'):
    src=base/name; dst=dest/name
    assert not dst.exists()
    shutil.copyfile(src,dst)
    assert src.read_bytes()==dst.read_bytes()
result=json.loads((dest/'managed-candidate-results.json').read_text(encoding='utf8'))
for name in ('baseline','candidate','tamper-after','typescript','failure-then-success'):
    assert result[name]['exit']==0
for name in ('tamper-before','extra-file'):
    assert result[name]['exit']!=0
assert '"calls":[]' in result['candidate']['stdout']
assert '"calls":[]' in result['tamper-before']['stdout']
assert '"calls":[]' in result['extra-file']['stdout']
print('host report archived; expectations passed; hashes:')
for name in ('managed-candidate-results.json','probe-test.cjs','managed-race-results.json','probe-race.cjs'):
    print(name,hashlib.sha256((dest/name).read_bytes()).hexdigest())
