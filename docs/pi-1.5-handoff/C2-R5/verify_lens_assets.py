import hashlib
import json
from pathlib import Path
import tarfile

out=Path(__file__).resolve().parent
manifest=json.loads((out/'lens-assets-candidate.json').read_text(encoding='utf-8'))
archive=out/'lens-assets-candidate.tgz'
h=hashlib.sha256(archive.read_bytes()).hexdigest()
expected={r['path']:r for r in manifest['files']}
bad=[]
with tarfile.open(archive,'r:gz') as t:
    members=t.getmembers()
    names=[m.name for m in members]
    if len(names)!=len(set(names)): raise RuntimeError('duplicate members')
    for m in members:
        if not m.isfile() or m.name not in expected: bad.append(m.name); continue
        data=t.extractfile(m).read()
        if len(data)!=expected[m.name]['bytes'] or hashlib.sha256(data).hexdigest()!=expected[m.name]['sha256']: bad.append(m.name)
missing=sorted(set(expected)-set(names))
result={'archive_sha256':h,'matches_archive_manifest':h==manifest['archive_sha256'],'expected_files':len(expected),'members':len(names),'bad':bad,'missing':missing}
(out/'lens-assets-verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
if not result['matches_archive_manifest'] or bad or missing: raise SystemExit(1)
