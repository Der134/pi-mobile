import hashlib
import io
import json
from pathlib import Path
import tarfile
import urllib.request

out = Path(__file__).resolve().parent
url = 'https://registry.npmjs.org/tree-sitter-wasms/-/tree-sitter-wasms-0.1.13.tgz'
with urllib.request.urlopen(url, timeout=60) as response:
    blob = response.read()
    status = response.status
mapping = json.loads((out / 'license-candidate-mapping.json').read_text(encoding='utf8'))
with tarfile.open(fileobj=io.BytesIO(blob), mode='r:gz') as archive:
    members = {m.name:m for m in archive.getmembers() if m.isfile()}
    manifest = json.loads(archive.extractfile(members['package/package.json']).read())
    notices = []
    for name, member in members.items():
        if name.count('/') == 1 and any(x in name.lower() for x in ('license', 'notice', 'copying')):
            data = archive.extractfile(member).read()
            dest = out / ('tree-sitter-wasms-' + name.split('/')[-1])
            dest.write_bytes(data)
            notices.append({'archive_path':name, 'saved':dest.name, 'sha256':hashlib.sha256(data).hexdigest()})
    rows = []
    for grammar in mapping['grammar_wasm']:
        name = grammar['path'].split('/')[-1]
        candidates = [p for p in members if p.split('/')[-1] == name]
        matches = []
        for candidate in candidates:
            data = archive.extractfile(members[candidate]).read()
            digest = hashlib.sha256(data).hexdigest()
            matches.append({'path':candidate, 'sha256':digest, 'matches_candidate':digest == grammar['sha256']})
        rows.append({'grammar':name, 'candidate_sha256':grammar['sha256'], 'upstream_matches':matches})
result = {'url':url, 'http_status':status, 'archive_bytes':len(blob), 'archive_sha256':hashlib.sha256(blob).hexdigest(), 'manifest':manifest, 'root_notices':notices, 'grammars':rows, 'scope':'byte match does not establish source version, copyright provenance or notice applicability'}
(out/'grammar-upstream-evidence.json').write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n', encoding='utf8')
print(json.dumps({'status':status,'notices':len(notices),'grammar_matches':sum(any(x['matches_candidate'] for x in r['upstream_matches']) for r in rows),'grammar_count':len(rows)}))
