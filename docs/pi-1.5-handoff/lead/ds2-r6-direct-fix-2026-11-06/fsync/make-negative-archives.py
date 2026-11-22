import hashlib
import io
import json
from pathlib import Path
import tarfile

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
base=root/'app/assets/engine/npm.tgz'
work=root/'entry-negative-archives'
work.mkdir()
missing=work/'npm-missing.tgz'
duplicate=work/'npm-duplicate.tgz'
target='npm/lib/cli.js'
target_count=0
with tarfile.open(base,'r|gz') as src, tarfile.open(missing,'w|gz',compresslevel=1) as m, tarfile.open(duplicate,'w|gz',compresslevel=1) as d:
    for entry in src:
        data=src.extractfile(entry).read() if entry.isfile() else None
        if entry.name == target:
            target_count += 1
            target_info=entry
            target_data=data
        else:
            m.addfile(entry,io.BytesIO(data) if data is not None else None)
        d.addfile(entry,io.BytesIO(data) if data is not None else None)
    assert target_count==1 and target_data is not None
    changed=bytearray(target_data)
    changed[-1] ^= 1
    d.addfile(target_info,io.BytesIO(changed))
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
records={'base_sha256':digest(base),'missing_sha256':digest(missing),'duplicate_sha256':digest(duplicate),'removed':target,'duplicate':target,'duplicate_last_differs':True,'method':'retain real tar contents except stated controlled mutation'}
(out/'NEGATIVE-ARCHIVES.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print(json.dumps(records,indent=2))
