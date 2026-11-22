from pathlib import Path
import shutil,hashlib
base=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06')
dest=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix/candidate-managed-version-v6')
for name in ('unmanaged-probe.cjs','unmanaged-results.json'):
    source=base/name; target=dest/name
    assert not target.exists()
    shutil.copyfile(source,target)
    assert source.read_bytes()==target.read_bytes()
    print(name,hashlib.sha256(target.read_bytes()).hexdigest())
