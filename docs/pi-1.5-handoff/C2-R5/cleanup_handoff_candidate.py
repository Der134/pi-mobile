import json
from pathlib import Path
import shutil
import tempfile

out=Path(__file__).resolve().parent/'handoff-20261105'
info=json.loads((out/'candidate-input.json').read_text(encoding='utf8'))
declared=Path((out/'temporary-root.txt').read_text(encoding='utf8').strip())
root=declared.resolve()
if declared.is_symlink() or root!=Path(info['candidate_root']).resolve() or root.parent!=Path(tempfile.gettempdir()).resolve() or not root.name.startswith('pipocket-c2-handoff-'):
    raise RuntimeError('temporary root identity mismatch')
if not root.is_dir(): raise RuntimeError('expected temporary root missing')
shutil.rmtree(root)
result={'temporary_root':str(root),'absent_after_cleanup':not root.exists(),'scope':'only newly created C2 handoff candidate; prior denied roots untouched'}
(out/'candidate-cleanup.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result,indent=2))
if root.exists(): raise SystemExit(1)
