import hashlib,json,tarfile
from pathlib import Path
out=Path(__file__).resolve().parent
src=Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3\fixed-npm.tgz')
h=hashlib.sha256(src.read_bytes()).hexdigest()
if h!='44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5':raise SystemExit('fixed npm mismatch')
with tarfile.open(src,'r:gz') as t:
 if any(Path(x.name).name.lower()=='auth.json' for x in t.getmembers()):raise SystemExit('auth entry forbidden')
archive=out/'android-lens-fixture.tar'
with tarfile.open(archive,'w') as t:
 t.add(src,arcname='fixed-npm.tgz')
 t.add(out/'android-faux.ts',arcname='android-faux.ts')
digest=hashlib.sha256(archive.read_bytes()).hexdigest()
(out/'android-lens-fixture.json').write_text(json.dumps({'sha256':digest,'bytes':archive.stat().st_size,'fixed_npm_sha256':h},indent=2),encoding='utf-8')
print('fixture',archive.stat().st_size,digest)
