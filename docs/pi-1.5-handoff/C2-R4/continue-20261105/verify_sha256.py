import hashlib,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
manifest=root/'SHA256.json'
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
def actual():return {x.relative_to(root).as_posix():x for x in root.rglob('*') if x.is_file() and x!=manifest}
items=actual()
if sys.argv[1:]==['--write']:
 data={'algorithm':'sha256','scope':'continue-20261105 excluding SHA256.json','files':{k:sha(items[k]) for k in sorted(items)}}
 manifest.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
 print('wrote',len(items));raise SystemExit(0)
if sys.argv[1:]:raise SystemExit('Usage: python verify_sha256.py [--write]')
expected=json.loads(manifest.read_text(encoding='utf8'))['files']
missing=sorted(set(expected)-set(items));extra=sorted(set(items)-set(expected));changed=[k for k in sorted(set(expected)&set(items)) if sha(items[k])!=expected[k]]
print(json.dumps({'expected':len(expected),'found':len(items),'missing':missing,'extra':extra,'changed':changed},ensure_ascii=False))
raise SystemExit(bool(missing or extra or changed))
