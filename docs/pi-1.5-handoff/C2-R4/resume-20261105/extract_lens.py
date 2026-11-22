import hashlib,json,tarfile
from pathlib import Path
out=Path(__file__).resolve().parent; task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
src=Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3\fixed-npm.tgz')
h=hashlib.sha256(src.read_bytes()).hexdigest()
if h!='44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5': raise SystemExit('fixed npm hash mismatch')
dest=task/'lens-agent';dest.mkdir()
with tarfile.open(src,'r:gz') as t:
 members=t.getmembers()
 if any(Path(m.name).name.lower()=='auth.json' for m in members):raise SystemExit('auth entry forbidden')
 t.extractall(dest,members=members,filter='data')
p=dest/'npm/node_modules/pi-lens/package.json'
a=json.loads(p.read_text(encoding='utf-8'))
print('lens',a['version'],'dir',p.parent)
if a['version']!='4.4.8':raise SystemExit('wrong version')
