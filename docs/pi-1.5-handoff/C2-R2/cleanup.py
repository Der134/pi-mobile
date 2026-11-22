import json
from pathlib import Path
import shutil

out=Path(__file__).resolve().parent
work=Path(json.loads((out/'baseline/work-location.json').read_text())['work'])
parent=Path(r'C:\Users\12648\AppData\Local\Temp').resolve(strict=True)
resolved=work.resolve(strict=True)
if resolved.parent != parent or not resolved.name.startswith('pipocket-c2-') or work.is_symlink():
    raise SystemExit('Refusing cleanup: path is not this task\'s direct temporary child')
result={'requested':str(work),'resolved':str(resolved),'expected_parent':str(parent)}
try:
    shutil.rmtree(resolved)
    result['error']=None
except Exception as exc:
    result['error']=repr(exc)
result['exists_after']=resolved.exists()
(out/'cleanup.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
if result['exists_after'] or result['error']: raise SystemExit(1)
