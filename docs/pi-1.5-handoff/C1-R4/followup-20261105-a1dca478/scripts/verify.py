import sys,json,hashlib,pathlib
from concurrent.futures import ThreadPoolExecutor
root=pathlib.Path(sys.argv[1]).resolve();rows=json.loads((root/'SHA256.json').read_text(encoding='utf8'))
def test(x):
 p=(root/x['path']).resolve();assert p.is_relative_to(root) and p.is_file();assert p.stat().st_size==x['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],x['path']
with ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(test,rows))
actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p!=root/'SHA256.json'};assert actual=={x['path'] for x in rows}
print(json.dumps({'matched':len(rows),'manifestSha256':hashlib.sha256((root/'SHA256.json').read_bytes()).hexdigest()}))
