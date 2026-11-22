import sys,json,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(sys.argv[1]).resolve();manifest=root/'SHA256.json';rows=json.loads(manifest.read_text(encoding='utf8'))
def verify(row):
 p=(root/row['path']).resolve();assert p.is_relative_to(root),row['path'];assert p.is_file(),row['path'];h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 assert p.stat().st_size==row['bytes'] and h.hexdigest()==row['sha256'],row['path']
with ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(verify,rows))
actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p!=manifest};assert actual=={x['path'] for x in rows},'Unlisted or missing files'
print(json.dumps({'files':len(rows),'matched':len(rows),'manifestSha256':hashlib.sha256(manifest.read_bytes()).hexdigest()}))
